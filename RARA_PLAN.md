# PLAN RARA — Agen 2 Recommender + Orkestrasi LangGraph (Fase 3-4)

Branch kamu: `rara/graph` → merge ke `main` lewat PR.
Yang udah jadi (Ario): Agen 1 di `agents/classifier_agent.py`, skema state di `agents/state.py`. Baca dulu dua file itu.

**SETUP PERTAMA (wajib setelah clone):**
```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt   # atau: kagglehub pandas scikit-learn langchain langchain-core langgraph langchain-google-genai python-dotenv joblib
.venv/bin/python train_classifier.py        # generate folder models/ (±10 detik)
```

State yang kamu baca: `mbti_type` (dari Agen 1). State yang kamu isi: `majors`.

---

## Langkah 1 — `agents/recommender_agent.py`

Bikin fungsi lookup + node LangGraph:

```python
import pandas as pd

_df = pd.read_csv("dataset/mbti_major_dataset.csv")

def recommend(mbti_type: str) -> list[dict]:
    """Ambil top-3 jurusan dari dataset berdasarkan tipe MBTI."""
    row = _df[_df["MBTI_Type"] == mbti_type].iloc[0]
    return [
        {"major": row["Major_1"], "confidence": row["Confidence_1"], "reasoning": row["Reasoning_1"]},
        {"major": row["Major_2"], "confidence": row["Confidence_2"], "reasoning": row["Reasoning_2"]},
        {"major": row["Major_3"], "confidence": row["Confidence_3"], "reasoning": row["Reasoning_3"]},
    ]

def recommender_node(state: dict) -> dict:
    return {"majors": recommend(state["mbti_type"])}
```

Tes cepat: `recommend("INTJ")` harus balikin Teknik Informatika, Matematika, Arsitektur.
Catatan: kolom `Major_1/2/3` per tipe MBTI itu konsisten di dataset, jadi ambil 1 baris cukup.

## Langkah 2 — `graph.py` (orkestrasi + visualisasi WAJIB)

```python
from langgraph.graph import StateGraph, START, END
from agents.state import MASState
from agents.classifier_agent import classify_node
from agents.recommender_agent import recommender_node

def explainer_placeholder(state):   # sementara, nanti diganti punya Citra
    return {"explanation": f"placeholder untuk {state['mbti_type']}"}

def build_graph():
    g = StateGraph(MASState)
    g.add_node("classifier", classify_node)
    g.add_node("recommender", recommender_node)
    g.add_node("explainer", explainer_placeholder)
    g.add_edge(START, "classifier")
    g.add_edge("classifier", "recommender")
    g.add_edge("recommender", "explainer")
    g.add_edge("explainer", END)
    return g.compile()

if __name__ == "__main__":
    import pandas as pd
    df = pd.read_csv("dataset/mbti_major_dataset.csv")
    row = df.iloc[0]
    answers = [row[f"Q{i}"] for i in range(1, 61)]

    app = build_graph()
    result = app.invoke({"answers": answers})
    print(result["mbti_type"], result["majors"])

    # VISUALISASI (wajib untuk laporan!)
    from pathlib import Path
    Path("outputs").mkdir(exist_ok=True)
    png = app.get_graph().draw_mermaid_png()
    Path("outputs/graph.png").write_bytes(png)
    print("graph.png tersimpan")
```

Jalankan: `.venv/bin/python graph.py` → cek `outputs/graph.png` muncul diagram 3 node.

## Langkah 3 — Rapihkan

- [ ] Bikin branch `rara/graph`, commit 2 file + `outputs/graph.png`
- [ ] Push + bikin PR ke `main`
- [ ] Setelah Citra selesai, ganti `explainer_placeholder` jadi `explain_node` dari `agents/explainer_agent.py`

## Langkah 4 — Web UI (`app.py` + template)

Setelah graph.py jalan, bikin web biar demo-nya kebayakan (UI gak wajib, tapi bikin nilai plus):

```bash
.venv/bin/pip install flask
```

tambah `flask` ke `requirements.txt` juga.

**`app.py`:**
```python
from flask import Flask, render_template, request
from graph import build_graph

app = Flask(__name__)
graph_app = build_graph()

@app.route("/")
def index():
    return render_template("index.html")  # form 60 soal di sini

@app.route("/result", methods=["POST"])
def result():
    answers = [int(request.form.get(f"q{i}")) for i in range(1, 61)]
    state = graph_app.invoke({"answers": answers})
    return render_template("result.html", state=state)

if __name__ == "__main__":
    app.run(debug=True)
```

**`templates/index.html`:** halaman tes — render 60 soal dari `dataset/mbti_questionnaire.csv`, tiap soal 3 pilihan radio (Setuju = 1, Netral = 0, Tidak = -1).

**`templates/result.html`:**
- Kartu besar tipe MBTI (mis. `INTJ`) + progress bar confidence
- List top-3 jurusan + bar kecocokan
- Paragraf `explanation` dari Agen 3
- `<img src="/outputs/graph.png">` — diagram MAS-nya, biar dosen lihat visualisasi node-edge langsung di web

Soal file soal bisa ditaruh di `app.py` via pandas pas startup.

Jalankan: `.venv/bin/python app.py` → buka http://127.0.0.1:5000

## Definition of Done
- [ ] `graph.py` jalan end-to-end tanpa error
- [ ] `outputs/graph.png` ada isinya (untuk laporan)
- [ ] `app.py` jalan: isi tes di browser → hasil muncul di `/result`
- [ ] Kalau diarahkan ke `explain_node` Citra, graph (dan web) tetap jalan
