# PLAN CITRA — Enhancement: LLM, UI, Laporan

Kode inti sudah jadi (Ario): `agents/explainer_agent.py` (Gemini kalau ada key, template kalau tidak), `app.py` Streamlit.
Branch: `citra/enhance` -> PR ke `main`.

## Setup
```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python train_classifier.py
# .env (jangan di-push): GOOGLE_API_KEY=<aistudio.google.com/apikey>, LANGSMITH_* (lihat README)
```
Jalanin UI: `.venv/bin/streamlit run app.py`

## Tugas
- [ ] Isi `GOOGLE_API_KEY`, tes Agen 3 pakai Gemini beneran (tab Models di LangSmith harus keisi).
- [ ] Perbaiki `SYSTEM_PROMPT` di `agents/explainer_agent.py` biar penjelasan lebih bagus.
- [ ] Rapikan tampilan Streamlit (`app.py`): urutan soal per dimensi, kartu hasil, sidebar info kelompok.
- [ ] Tulis laporan (`LAPORAN.md`): studi kasus, arsitektur MAS (`outputs/graph.png`), peran tiap agen, hasil model (`models/eval_report.txt`), screenshot, pembagian tugas.
- [ ] Screenshot Streamlit buat laporan.
- [ ] Submit presensi LMS.
