import pandas as pd
import streamlit as st

from graph import build_graph

st.set_page_config(page_title="MBTI → Jurusan", layout="centered")
st.title("Tes Kepribadian MBTI → Rekomendasi Jurusan")
st.sidebar.markdown("**MindTrio AI**\n\nAgen: Classifier → Recommender → Explainer")

questions = pd.read_csv("dataset/mbti_questionnaire.csv")
LABEL = {1: "Setuju", 0: "Netral", -1: "Tidak setuju"}

with st.form("tes"):
    answers = [
        st.radio(f"{q.id}. {q.question}", (-1, 0, 1), index=1, format_func=LABEL.get, horizontal=True, key=f"q{q.id}")
        for q in questions.itertuples()
    ]
    submitted = st.form_submit_button("Lihat hasil", use_container_width=True)

if submitted:
    graph_app = build_graph()
    with st.spinner("Agen bekerja..."):
        state = graph_app.invoke({"answers": answers})
    if state.get("error"):
        st.warning(state["explanation"])
        st.stop()
    st.header(f"Tipe: {state['mbti_type']}")
    st.progress(state["mbti_confidence"], text=f"keyakinan {state['mbti_confidence']:.0%}")
    st.subheader("Rekomendasi jurusan")
    for m in state["majors"]:
        st.progress(m["confidence"], text=f"{m['major']} — {m['confidence']:.0%}")
        st.caption(m["reasoning"])
    st.subheader("Penjelasan")
    st.write(state["explanation"])
    st.subheader("Diagram orkestrasi MAS")
    st.image("outputs/graph.png") if __import__("os").path.exists("outputs/graph.png") else st.code(graph_app.get_graph().draw_mermaid())
