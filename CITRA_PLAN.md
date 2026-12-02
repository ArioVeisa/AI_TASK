# PLAN CITRA — Agen 3 Explainer (LLM) + Laporan & Demo (Fase 3 & 5)

Branch kamu: `citra/explainer` → merge ke `main` lewat PR.
Yang udah jadi: Agen 1 (`agents/classifier_agent.py`), skema state (`agents/state.py`).

**SETUP PERTAMA (wajib setelah clone):**
```bash
python3 -m venv .venv
.venv/bin/pip install kagglehub pandas scikit-learn langchain langchain-core langgraph langchain-google-genai python-dotenv joblib
.venv/bin/python train_classifier.py        # generate folder models/ (±10 detik)
```
Tunggu Rara commit `agents/recommender_agent.py` + `graph.py` dulu — atau lihat `RARA_PLAN.md` untuk format state `majors`.

State yang kamu baca: `mbti_type`, `mbti_confidence`, `majors` (list of {major, confidence, reasoning}).
State yang kamu isi: `explanation` (teks penjelasan buat user).

---

## Langkah 1 — API key Gemini

1. Ambil API key gratis di https://aistudio.google.com/apikey
2. Bikin file `.env` di root project (JANGAN di-push — udah masuk `.gitignore`):
   ```
   GOOGLE_API_KEY=isi_key_kamu
   LANGSMITH_TRACING=true
   LANGSMITH_API_KEY=isi_key_langsmith
   LANGSMITH_PROJECT=mbti-mas
   ```
   Key LangSmith: https://smith.langchain.com → Settings → API Keys. Dengan 3 env var ini, setiap invoke graph otomatis ke-trace di dashboard (gak perlu ubah kode).

## Langkah 2 — `agents/explainer_agent.py`

```python
import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()
_llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash", api_key=os.environ["GOOGLE_API_KEY"])

SYSTEM_PROMPT = """Kamu adalah konselor akademik AI. Tugasmu menjelaskan hasil
rekomendasi jurusan kepada siswa berdasarkan tipe kepribadian MBTI-nya.
Jelaskan dengan bahasa Indonesia yang santai dan mudah dipahami siswa SMA:
1. Apa arti tipe MBTI-nya (singkat, 2-3 kalimat).
2. Kenapa jurusan-jurusan yang direkomendasikan cocok untuknya (pakai field 'reasoning').
3. Tutup dengan satu kalimat motivasi singkat.
Jangan mengarang jurusan di luar data yang diberikan."""

def explain(state: dict) -> str:
    majors = "\n".join(
        f"- {m['major']} (kecocokan {m['confidence']:.0%}): {m['reasoning']}"
        for m in state["majors"]
    )
    user_msg = (
        f"Tipe MBTI siswa: {state['mbti_type']} (confidence {state['mbti_confidence']:.0%})\n"
        f"Rekomendasi jurusan:\n{majors}"
    )
    response = _llm.invoke([
        ("system", SYSTEM_PROMPT),
        ("human", user_msg),
    ])
    return response.content

def explain_node(state: dict) -> dict:
    return {"explanation": explain(state)}
```

Tes cepat (satu baris):
```python
from agents.explainer_agent import explain_node
print(explain_node({"mbti_type": "INTJ", "mbti_confidence": 0.99,
                    "majors": [{"major": "Teknik Informatika", "confidence": 0.92,
                                "reasoning": "Analytical thinking dan problem solving"}]}))
```

## Langkah 3 — Styling Streamlit + demo + screenshot LangSmith

Rara bikin app dasar (`app.py`, lihat `RARA_PLAN.md` Langkah 4). Kamu ambil alih tampilan & demo:

1. **Styling Streamlit** (tetap di `app.py`, gak perlu CSS file):
   - `st.set_page_config(...)` + emoji judul biar ramah
   - `st.progress()` buat confidence & kecocokan jurusan
   - `st.badge`/`st.markdown` buat badge tipe MBTI
   - sidebar kecil: info kelompok + anggota
2. **Demo:** `streamlit run app.py`, jalanin alur tes di browser sampe penjelasan muncul — ini yang ditunjukin ke dosen.
3. **Screenshot LangSmith (bukti wajib buat laporan):** dari dashboard smith.langchain.com, buka satu trace invoke → screenshot tampilan node classifier → recommender → explainer berurutan. Ini bukti agen saling terhubung.

CLI bonus (opsional, kalau sempat): `main.py` buat tes cepat tanpa browser — loop 60 soal di terminal, invoke graph, print hasil.

## Langkah 4 — Laporan & Demo

Struktur laporan:
1. Studi kasus + nama kelompok & anggota
2. Arsitektur MAS: diagram `outputs/graph.png` + peran tiap agen (1 paragraf per agen)
3. Model klasifikasi: dataset, akurasi (lihat `models/eval_report.txt`), why LogReg
4. Demo: screenshot Streamlit (halaman tes → hasil + diagram) + screenshot trace LangSmith
5. Pembagian tugas anggota

## Definition of Done
- [ ] `agents/explainer_agent.py` balikin penjelasan Bahasa Indonesia yang nyambung
- [ ] Web (Streamlit) jalan end-to-end (isi tes di browser → hasil + penjelasan tampil)
- [ ] Trace LangSmith ke-record + screenshot buat laporan
- [ ] Laporan lengkap + screenshot
