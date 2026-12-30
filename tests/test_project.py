import csv
import os
import unittest
from pathlib import Path
from unittest.mock import patch

os.environ['LANGSMITH_TRACING'] = 'false'

import landing
from agents.recommender_agent import recommend
from graph import graph
from streamlit.testing.v1 import AppTest


landing.RELAY_SECONDS = 0  # tes tidak perlu menunggu animasi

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
        app.button(key='start_landing').click().run()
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
        self.assertTrue(any('Ini hasil dari jawabanmu' in item.value for item in app.markdown))
        app.run()
        self.assertEqual(app.session_state['result']['mbti_type'], 'INTJ')
        app.button(key='restart').click().run()
        self.assertIsNone(app.radio[0].value)
        for _ in range(60):
            app.radio[0].set_value(0).run()
            app.button(key='next_question').click().run()
        self.assertEqual(app.session_state['result']['error'], 'Keyakinan rendah')
        self.assertFalse(app.exception)
        self.assertTrue(any('belum kebaca' in h.value for h in app.header))
        app.button(key='previous_question').click().run()
        self.assertEqual(len(app.radio), 1)

    def test_known_type_skips_classifier(self):
        for known, expected in [('ENFP', ['validator', 'recommender', 'explainer']), ('ABCD', ['validator', 'reject'])]:
            with self.subTest(known=known), patch.dict(os.environ, {'LLM_API_KEY': ''}):
                self.assertEqual([node for event in graph.stream({'known_type': known}) for node in event], expected)

    @patch.dict(os.environ, {'LLM_API_KEY': ''})
    def test_ui_known_type(self):
        app = AppTest.from_file(Path(__file__).resolve().parents[1] / 'app.py').run()
        app.button(key='start_known').click().run()
        self.assertEqual(app.selectbox(key='type_input').value, 'INTJ')
        app.selectbox(key='type_input').set_value('ENFP').run()
        app.text_input(key='name_input').input('Rara').run()
        app.button(key='start_questionnaire').click().run()
        self.assertFalse(app.exception)
        self.assertEqual(app.session_state['result']['mbti_type'], 'ENFP')
        self.assertEqual(app.expander[0].label, 'Komunikasi')
        app.button(key='change_type').click().run()
        self.assertEqual((app.text_input(key='name_input').value, app.selectbox(key='type_input').value), ('Rara', 'ENFP'))
        app.button(key='start_questionnaire').click().run()
        app.button(key='restart').click().run()
        self.assertEqual(len(app.radio), 1)

    @patch.dict(os.environ, {'LLM_API_KEY': ''})
    def test_mostly_neutral_still_gets_estimate(self):
        answers = [-1, -1, 1, 1] * 2 + [0] * 52  # 87% netral, sisanya INTJ
        app = AppTest.from_file(Path(__file__).resolve().parents[1] / 'app.py')
        for key, value in {'started': True, 'participant_name': 'Rara', 'question_position': 60,
                           'answers': dict(enumerate(answers, 1))}.items():
            app.session_state[key] = value
        app.run()
        self.assertFalse(app.exception)
        self.assertEqual(app.session_state['result']['mbti_type'], 'INTJ')
        self.assertLess(app.session_state['result']['mbti_confidence'], 0.5)
        self.assertTrue(any('Perkiraan' in h.value for h in app.header))
        self.assertEqual(len(app.expander), 3)
        other = next(b for b in app.button if b.key.startswith('choose_'))
        other.click().run()
        self.assertFalse(app.exception)
        self.assertEqual(app.session_state['result']['mbti_type'], other.key[-4:])
        app.button(key='change_type').click().run()
        self.assertEqual(app.session_state['result']['mbti_type'], 'INTJ')

    @patch.dict(os.environ, {'LLM_API_KEY': ''})
    def test_all_neutral_can_pick_type(self):
        app = AppTest.from_file(Path(__file__).resolve().parents[1] / 'app.py')
        for key, value in {'started': True, 'participant_name': 'Rara', 'question_position': 60,
                           'answers': {i: 0 for i in range(1, 61)}}.items():
            app.session_state[key] = value
        app.run()
        app.selectbox(key='fallback_type').set_value('ISFJ').run()
        self.assertFalse(app.exception)
        self.assertEqual(app.session_state['result']['mbti_type'], 'ISFJ')

    def test_relay_uses_real_result(self):
        state = {'mbti_type': 'ENFP', 'mbti_confidence': 0.43, 'majors': recommend('ENFP')}
        html = landing.relay(state, sample('ENFP'))
        self.assertEqual(html.count('--c:'), 60)
        self.assertIn('Paling dekat ENFP, yakin 43%', html)
        self.assertIn('Jurusan: Komunikasi, Marketing, Psikologi', html)
        self.assertEqual(landing.relay({'mbti_type': 'ENFP', 'majors': recommend('ENFP')}, [], 'ENFP').count('--c:'), 0)

    def test_failure_clears_relay(self):
        def broken(*args, **kwargs):
            yield {'recommender': {'mbti_type': 'INTJ', 'majors': recommend('INTJ')}}
            raise RuntimeError
        app = AppTest.from_file(Path(__file__).resolve().parents[1] / 'app.py')
        for key, value in {'started': True, 'participant_name': 'Rara', 'question_position': 60, 'own_type': 'INTJ'}.items():
            app.session_state[key] = value
        with patch.object(type(graph), 'stream', broken):
            app.run()
        self.assertTrue(app.error)
        self.assertFalse(any('class="relay"' in item.proto.body for item in app.get('html')))

    def test_landing_answer_carries_over(self):
        app = AppTest.from_file(Path(__file__).resolve().parents[1] / 'app.py').run()
        app.button(key='hero_answer_0').click().run()
        app.text_input(key='name_input').input('Rara').run()
        app.button(key='start_questionnaire').click().run()
        self.assertEqual(app.session_state['answers'], {1: -1})
        self.assertNotEqual(app.radio[0].key, 'q1')
        app.button(key='previous_question').click().run()
        self.assertEqual((app.radio[0].key, app.radio[0].value), ('q1', -1))
