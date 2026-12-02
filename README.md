# AI_TASK — Multi-Agent System (MAS): Rekomendasi Jurusan Berdasarkan MBTI

Tugas Besar mata kuliah AI. Sistem MAS yang merekomendasikan jurusan kuliah berdasarkan tipe kepribadian MBTI, dibangun dengan **LangChain + LangGraph** (tracing: **LangSmith**, UI: **Streamlit**).

- **Kelompok:** MindTrio AI
- **Anggota:** Ario, Rara, Citra
- **Dataset:** [MBTI Rekomendasi Jurusan](https://www.kaggle.com/datasets/naufalgibran98/mbti-rekomendasi-jurusan-berdasarkan-kepribadian) (3488 baris, 60 soal kuesioner, 16 tipe MBTI, 10 jurusan)

## Arsitektur (3 agen)

```
START ─► [ Agen 1: MBTI Classifier ] ─► [ Agen 2: Major Recommender ] ─► [ Agen 3: Explainer ] ─► END
          sklearn, 60 jawaban →          lookup dataset → top-3          Gemini → penjelasan
          tipe MBTI + confidence          jurusan + skor                 buat siswa
```

- Agen 1 = **model AI services (klasifikasi)** — penuhi syarat wajib tugas
- Visualisasi node-edge: `outputs/graph.png` (auto-generate dari LangGraph) — syarat wajib

## Setup (sekali, setelah clone)

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python train_classifier.py   # latih model → folder models/ (±10 detik)
```

Bikin file `.env` di root (tidak di-push):

```
GOOGLE_API_KEY=...          # aistudio.google.com/apikey (Agen 3)
LANGSMITH_TRACING=true      # tracing agen di smith.langchain.com
LANGSMITH_API_KEY=...
LANGSMITH_PROJECT=mbti-mas
```

## Cara Jalanin

```bash
.venv/bin/python graph.py   # sanity check: jalankan pipeline 3 agen + generate outputs/graph.png
.venv/bin/streamlit run app.py   # demo utama: Streamlit — isi tes di browser → hasil + diagram MAS
```

## Cara Pengerjaan (per anggota)

| Siapa | Baca | Kerjakan |
|---|---|---|
| **Ario** (ML) | — | ✅ Selesai: `train_classifier.py` + `agents/classifier_agent.py` (Fase 2) |
| **Rara** (Graph) | [`RARA_PLAN.md`](RARA_PLAN.md) | `agents/recommender_agent.py` + `graph.py` + visualisasi `graph.png` + web `app.py` |
| **Citra** (LLM/Docs) | [`CITRA_PLAN.md`](CITRA_PLAN.md) | `agents/explainer_agent.py` + styling web + laporan + demo |

Rundown lengkap semua fase: [`ROADMAP.md`](ROADMAP.md).

**Alur kerja git:** setiap orang kerja di branch sendiri (`rara/graph`, `citra/explainer`), push ke branch itu, lalu merge ke `main` lewat Pull Request. Jangan commit langsung ke `main`.

## Struktur Repo

```
dataset/          # CSV MBTI + kuesioner (dari Kaggle)
agents/           # kode 3 agen
models/           # hasil train (di-generate, tidak di-push)
outputs/          # graph.png + hasil demo (di-generate)
train_classifier.py   # Fase 2: training model
graph.py              # Fase 4: orkestrasi LangGraph + visualisasi
app.py                # Fase 5: UI Streamlit
```
