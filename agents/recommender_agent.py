"""Agen 2 — Major Recommender: lookup top-3 jurusan dari dataset per tipe MBTI."""
import pandas as pd

_df = pd.read_csv("dataset/mbti_major_dataset.csv").drop_duplicates("MBTI_Type").set_index("MBTI_Type")


def recommend(mbti_type: str) -> list[dict]:
    row = _df.loc[mbti_type]
    return [
        {"major": row[f"Major_{i}"], "confidence": float(row[f"Confidence_{i}"]), "reasoning": row[f"Reasoning_{i}"]}
        for i in (1, 2, 3)
    ]


MBTI_TYPES = list(_df.index)
MAJOR_OPTIONS = sorted({name for i in (1, 2, 3) for name in _df[f"Major_{i}"]})


def recommender_node(state: dict) -> dict:
    majors = recommend(state["mbti_type"])
    preferred = state.get("preferred_major")
    return {"majors": sorted(majors, key=lambda item: item["major"] != preferred)}
