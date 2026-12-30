"""Shared state antar agen di LangGraph.

Setiap agen menerima state ini dan mengembalikan update untuk field-nya.
"""
from typing import TypedDict


class MASState(TypedDict, total=False):
    answers: list[int]          # 60 jawaban kuesioner, nilai -1/0/1 (diisi user)
    known_type: str             # tipe MBTI yang dipilih user sendiri; classifier dilewati
    preferred_major: str        # kandidat yang ingin didahulukan, jika ada
    mbti_type: str              # hasil Agen 1, mis. "INTJ"
    mbti_confidence: float      # confidence Agen 1 (0.0-1.0)
    mbti_scores: dict[str, float]  # probabilitas semua 16 tipe (Agen 1)
    majors: list[dict]          # hasil Agen 2: [{major, confidence, reasoning}, ...]
    explanation: str            # hasil Agen 3 (teks penjelasan buat user)
    explanation_source: str     # nama model atau template
    error: str                  # diisi kalau input invalid / confidence rendah
