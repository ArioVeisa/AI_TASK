"""Agen 1 — MBTI Classifier.

Load model hasil train_classifier.py, prediksi tipe MBTI
dari 60 jawaban kuesioner.
"""
import joblib
import numpy as np

_model = joblib.load("models/mbti_classifier.joblib")
_le = joblib.load("models/label_encoder.joblib")


def classify(answers: list[int]) -> dict:
    """Prediksi MBTI dari 60 jawaban (-1/0/1).

    Return: {"mbti_type": "INTJ", "confidence": 0.83,
             "mbti_scores": {"INTJ": 0.83, ...semua 16 tipe...}}
    """
    if len(answers) != 60:
        raise ValueError(f"butuh 60 jawaban, dapat {len(answers)}")
    probs = _model.predict_proba(np.array(answers).reshape(1, -1))[0]
    scores = {t: round(float(p), 4) for t, p in zip(_le.classes_, probs)}
    top = max(scores, key=scores.get)
    return {"mbti_type": top, "confidence": scores[top], "mbti_scores": scores}


def classify_node(state: dict) -> dict:
    """Node LangGraph: baca state['answers'], tulis hasil klasifikasi ke state."""
    result = classify(state["answers"])
    return {
        "mbti_type": result["mbti_type"],
        "mbti_confidence": result["confidence"],
        "mbti_scores": result["mbti_scores"],
    }
