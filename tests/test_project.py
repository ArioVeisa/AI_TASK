import csv
import os
import unittest
from pathlib import Path
from unittest.mock import patch

os.environ['LANGSMITH_TRACING'] = 'false'

from graph import graph
from streamlit.testing.v1 import AppTest


def sample(label):
    with open('dataset/mbti_major_dataset.csv', newline='') as source:
        row = next(row for row in csv.DictReader(source) if row['MBTI_Type'] == label)
    return [int(row[f'Q{i}']) for i in range(1, 61)]


class ProjectTest(unittest.TestCase):
    def test_stream_paths(self):
        for answers, expected in [
            ([1, 2, 3], ['validator', 'reject']),
            ([0] * 60, ['validator', 'classifier', 'low_confidence']),
            (sample('INTJ'), ['validator', 'classifier', 'recommender', 'explainer']),
        ]:
            with self.subTest(expected=expected):
                self.assertEqual([node for event in graph.stream({'answers': answers}) for node in event], expected)

    @patch.dict(os.environ, {'LLM_API_KEY': ''})
    def test_personalization_and_explanation_source(self):
        base = graph.invoke({'answers': sample('INTJ')})
        stronger = graph.invoke({'answers': sample('INTJ'), 'preferred_major': 'Arsitektur'})
        self.assertEqual(base['mbti_type'], stronger['mbti_type'])
        self.assertEqual(base['majors'][0]['major'], 'Teknik Informatika')
        self.assertEqual(stronger['majors'][0]['major'], 'Arsitektur')
        self.assertEqual(base['explanation_source'], 'template')
        self.assertNotEqual(base['majors'], graph.invoke({'answers': sample('ESFP')})['majors'])

    @patch.dict(os.environ, {'LLM_API_KEY': 'test-only', 'LLM_BASE_URL': 'https://example.test/v1', 'LLM_MODEL': 'cx/gpt-6-luna'})
    @patch('agents.explainer_agent.ChatOpenAI')
    def test_explainer_provider_labels(self, client):
        client.return_value.invoke.return_value.text = 'Bandingkan kurikulum.'
        result = graph.invoke({'answers': sample('INTJ')})
        self.assertEqual(client.call_args.kwargs['base_url'], 'https://example.test/v1')
        self.assertEqual(result['explanation_source'], 'cx/gpt-6-luna')
        self.assertEqual(result['explanation'], 'Bandingkan kurikulum.')
        client.return_value.invoke.side_effect = TimeoutError
        with self.assertLogs('agents.explainer_agent', level='WARNING'):
            result = graph.invoke({'answers': sample('INTJ')})
        self.assertEqual(result['explanation_source'], 'template')

    @patch.dict(os.environ, {'LLM_API_KEY': ''})
    def test_ui_completion_and_rerun(self):
        app = AppTest.from_file(Path(__file__).resolve().parents[1] / 'app.py').run()
        self.assertEqual(len(app.radio), 0)
        app.button(key='start_questionnaire').click().run()
        self.assertTrue(app.warning)
        app.text_input(key='name_input').input('Rara').run()
        app.button(key='start_questionnaire').click().run()
        self.assertTrue(any('Rara' in item.value for item in app.markdown))
        self.assertEqual(len(app.radio), 1)
        self.assertIsNone(app.radio[0].value)
        self.assertTrue(app.button(key='next_question').disabled)
        answers = sample('INTJ')
        for step in range(60):
            radio = app.radio[0]
            radio.set_value(answers[int(radio.key[1:]) - 1]).run()
            app.button(key='next_question').click().run()
            if step == 14:
                self.assertTrue(any('Informasi' in h.value for h in app.header))
                app.button(key='previous_question').click().run()
                self.assertEqual(app.radio[0].value, answers[int(app.radio[0].key[1:]) - 1])
                app.button(key='next_question').click().run()
        self.assertEqual(len(app.radio), 0)
        self.assertFalse(app.exception)
        self.assertEqual(app.session_state['result']['mbti_type'], 'INTJ')
        self.assertEqual(len(app.selectbox), 0)
        self.assertTrue(any('INTJ' in h.value for h in app.header))
        self.assertEqual(len(app.expander), 3)
        app.run()
        self.assertEqual(app.session_state['result']['mbti_type'], 'INTJ')
        app.button(key='restart').click().run()
        self.assertIsNone(app.radio[0].value)
        for _ in range(60):
            app.radio[0].set_value(0).run()
            app.button(key='next_question').click().run()
        self.assertEqual(app.session_state['result']['error'], 'Keyakinan rendah')
        self.assertTrue(app.warning)
        app.button(key='previous_question').click().run()
        self.assertEqual(len(app.radio), 1)
