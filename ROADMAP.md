# Tugas Besar AI — Multi-Agent System (MAS)

**Studi kasus:** Asisten rekomendasi jurusan kuliah berdasarkan kepribadian MBTI
**Nama kelompok:** MindTrio AI (alternatif: PersonaRoute, MBTImatch)
**Anggota:** Ario, Rara, Citra

## Pembagian Tugas

| Orang | Peran | Scope |
|---|---|---|
| **Ario** | ML Engineer | Fase 2 (train & evaluasi classifier) + Agen 1 Classifier |
| **Rara** | Agent & Graph Dev | Agen 2 Recommender + Fase 4 (orkestrasi LangGraph + visualisasi graph.png) + Fase 5 (Streamlit `app.py`) |
| **Citra** | LLM & Docs | Agen 3 Explainer (prompt Gemini) + styling Streamlit + Fase 6 (laporan, demo, screenshot LangSmith trace) |

Semua anggota: bantu tulis laporan bagian masing-masing + submit presensi ke LMS masing-masing.
Workflow: 1 branch per orang, merge ke main lewat PR biar rapi.
**Stack:** Python, LangChain, LangGraph, LangSmith, Streamlit, scikit-learn, Google Gemini

## Konsep Sistem (3 agen)

```
        ┌──────────────────┐
START ─►│ Agen 1:          │  Model klasifikasi (sklearn)
        │ MBTI Classifier  │  input : jawaban 60 soal (-1/0/1)
        └────────┬─────────┘  output: tipe MBTI + confidence
                 │
        ┌────────▼─────────┐
        │ Agen 2:          │  Lookup dataset mbti_major_dataset.csv
        │ Major Recommender│  input : tipe MBTI
        └────────┬─────────┘  output: top-3 jurusan + skor + reasoning mentah
                 │
        ┌────────▼─────────┐
        │ Agen 3:          │  LLM (Gemini) — merangkum jadi bahasa manusia
        │ Explainer        │  input : hasil agen 1 + 2
        └────────┬─────────┘  output: penjelasan rekomendasi
                 │
                END
```

- **Agen 1 = syarat wajib "model AI services (klasifikasi)"** — dilatih dari dataset, bukan prompt LLM.
- Agen 2 & 3 bebas, mendukung studi kasus.
- Visualisasi node-edge: `graph.get_graph().draw_mermaid_png()` (wajib laporan).

## Dataset (sudah didownload)

- `dataset/mbti_major_dataset.csv` — 3488 baris × 70 kolom: Q1–Q60 (nilai -1/0/1), `MBTI_Type` (16 kelas, seimbang 218/tipe), Major_1/2/3 + Confidence + Reasoning (10 jurusan unik).
- `dataset/mbti_questionnaire.csv` — 60 soal kuesioner Bahasa Indonesia + dimensi (E/I, S/N, T/F, J/P).
- Bersih: 0 missing, 0 duplicate.

## Struktur Folder

```
AI_TASK/
├── dataset/                  # data (done)
├── models/                   # hasil train classifier (.joblib)
├── agents/
│   ├── state.py              # shared state antar agen (TypedDict)
│   ├── classifier_agent.py   # Agen 1
│   ├── recommender_agent.py  # Agen 2
│   └── explainer_agent.py    # Agen 3 (LLM)
├── train_classifier.py       # training + evaluasi model
├── graph.py                  # StateGraph LangGraph + visualisasi
├── main.py                   # entry point (kuesioner interaktif di terminal)
└── outputs/                  # graph.png, hasil demo, screenshot
```

## Checklist Pengerjaan

### Fase 1 — Foundation (done)
- [x] Setup venv + install langchain, langgraph, scikit-learn, dll.
- [x] Download dataset Kaggle
- [x] Inspeksi dataset

### Fase 2 — Model Klasifikasi (Agen 1)
- [ ] `train_classifier.py`: split train/test, train baseline (LogisticRegression / RandomForest), evaluasi (accuracy, classification report)
- [ ] Simpan model ke `models/` (joblib)
- [ ] Catat akurasi buat laporan

### Fase 3 — Tiga Agen
- [ ] `agents/state.py`: skema state (answers, mbti_type, majors, explanation)
- [ ] Agen 1 Classifier: load model, prediksi MBTI dari jawaban
- [ ] Agen 2 Recommender: ambil top-3 jurusan dari dataset berdasar MBTI (pakai Confidence_1/2/3)
- [ ] Agen 3 Explainer: prompt Gemini → rangkum hasil jadi penjelasan natural

### Fase 4 — Orkestrasi LangGraph
- [ ] `graph.py`: StateGraph dengan 3 node + edge sequential
- [ ] Generate & simpan visualisasi graph → `outputs/graph.png` (WAJIB)
- [ ] (Opsional nilai plus) node Router di depan → graph bercabang

### Fase 5 — Web UI pakai Streamlit + Observability LangSmith
- [ ] Setup LangSmith tracing (WAJIB dari dosen): env vars di `.env` → setiap invoke graph ke-record di dashboard smith.langchain.com (bukti agen saling terhubung)
- [ ] `app.py`: aplikasi Streamlit satu file — form kuesioner → submit → jalankan graph → tampil hasil
- [ ] Halaman hasil: badge tipe MBTI + bar confidence, top-3 jurusan + kecocokan, penjelasan Agen 3, dan diagram node-edge (`draw_mermaid_png`) ditampilin di halaman
- [ ] Tambah `streamlit` ke `requirements.txt`

### Fase 6 — Demo & Laporan
- [ ] `main.py`: sesi interaktif — user jawab soal (subset ringkas boleh, misal 12 soal) → hasil rekomendasi
- [ ] Screenshot visualisasi graph + contoh output
- [ ] Tulis laporan: arsitektur MAS, peran tiap agen, akurasi model, flow diagram

## Setup Ulang (kalau ganti laptop)

```bash
python3 -m venv .venv
.venv/bin/pip install kagglehub pandas scikit-learn langchain langchain-core langgraph langchain-google-genai python-dotenv joblib
# API key Gemini: buat file .env berisi GOOGLE_API_KEY=...
```
