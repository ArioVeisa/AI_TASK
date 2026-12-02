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
   ```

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

## Langkah 3 — Styling web + demo (lebih diprioritaskan daripada CLI)

Rara bikin web dasar (`app.py` + `templates/`, lihat `RARA_PLAN.md` Langkah 4). Kamu ambil alih bagian tampilan & demo:

1. **`templates/index.html`** — bikin enak dipandang: judul "Tes Kepribadian MBTI", progress bar, radio button gede buat Setuju/Netral/Tidak.
2. **`templates/result.html`** — kartu hasil: badge tipe MBTI, bar confidence, list jurusan + persentase kecocokan, penjelasan, gambar diagram MAS.
3. CSS boleh plain (satu file `static/style.css`) — yang penting: jelas, kontras, mobile-friendly, angka persentase gak kepotong.
4. **Demo:** jalankan `app.py`, jalanin alur tes di browser sampe penjelasan muncul — ini yang ditunjukin ke dosen.

CLI bonus (opsional, kalau sempat): `main.py` buat tes cepat tanpa browser — loop 60 soal di terminal, invoke graph, print hasil.

## Langkah 4 — Laporan & Demo

Struktur laporan:
1. Studi kasus + nama kelompok & anggota
2. Arsitektur MAS: diagram `outputs/graph.png` + peran tiap agen (1 paragraf per agen)
3. Model klasifikasi: dataset, akurasi (lihat `models/eval_report.txt`), why LogReg
4. Demo: screenshot web (halaman tes → hasil rekomendasi → penjelasan + diagram graph)
5. Pembagian tugas anggota

## Definition of Done
- [ ] `agents/explainer_agent.py` balikin penjelasan Bahasa Indonesia yang nyambung
- [ ] Web jalan end-to-end (isi tes di browser → hasil + penjelasan tampil)
- [ ] Laporan lengkap + screenshot
