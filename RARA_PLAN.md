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

## Langkah 4 — Web UI Streamlit (`app.py`)

UI gak wajib tapi bikin demo lebih dapet. Satu file aja, gak perlu folder templates:

```bash
.venv/bin/pip install streamlit
```

tambah `streamlit` ke `requirements.txt` juga.

**`app.py`:**
```python
import pandas as pd
import streamlit as st
from graph import build_graph

st.set_page_config(page_title="MBTI → Jurusan", layout="centered")
st.title("🎯 Tes Kepribadian MBTI → Rekomendasi Jurusan")

questions = pd.read_csv("dataset/mbti_questionnaire.csv")
LABEL = {1: "Setuju", 0: "Netral", -1: "Tidak Setuju"}

with st.form("tes"):
    answers = []
    for _, q in questions.iterrows():
        v = st.radio(q["question"], (-1, 0, 1),
                     format_func=lambda v: LABEL[v], horizontal=True,
                     key=f"q{q['id']}")
        answers.append(v)
    submitted = st.form_submit_button("Lihat Hasil", use_container_width=True)

if submitted:
    graph_app = build_graph()
    with st.spinner("Agen-agen sedang bekerja... (lihat trace di LangSmith)"):
        state = graph_app.invoke({"answers": answers})

    st.subheader(f"Tipe kepribadianmu: {state['mbti_type']}")
    st.progress(state["mbti_confidence"], text=f"confidence {state['mbti_confidence']:.0%}")

    st.subheader("Rekomendasi jurusan")
    for m in state["majors"]:
        st.markdown(f"**{m['major']}** — kecocokan {m['confidence']:.0%}\n\n> {m['reasoning']}")

    st.subheader("Penjelasan")
    st.write(state["explanation"])  # muncul setelah Citra ganti placeholder

    st.subheader("Diagram orkestrasi MAS")
    st.image(graph_app.get_graph().draw_mermaid_png())
```

Jalankan: `.venv/bin/streamlit run app.py` → buka browser otomatis.

## Langkah 5 — Pastikan LangSmith nyatet

Selama env vars LangSmith ke-set (lihat README bagian setup), **setiap invoke otomatis ke-record** di smith.langchain.com — tiap node (classifier → recommender → explainer) keliatan sebagai run berurutan. Tes: jalankan app.py sekali, cek project di dashboard, screenshot buat laporan.

## Definition of Done
- [ ] `graph.py` jalan end-to-end tanpa error
- [ ] `outputs/graph.png` ada isinya (untuk laporan)
- [ ] `streamlit run app.py` jalan: isi tes di browser → hasil + diagram muncul
- [ ] Invoke ke-record di LangSmith dashboard
- [ ] Kalau diarahkan ke `explain_node` Citra, graph (dan web) tetap jalan
