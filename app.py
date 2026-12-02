import os

import pandas as pd
import streamlit as st

from graph import build_graph

st.set_page_config(page_title="Tes kepribadian dan jurusan", layout="centered")

# Serif untuk judul = nuansa konseling/cetak; satu aksen (terakota) dari theme di .streamlit/config.toml
st.markdown(
    """
<style>
.block-container {max-width: 760px; padding-top: 2.5rem;}
h1, h2, h3, .mbti {font-family: Georgia, 'Times New Roman', serif; font-weight: 600;}
h1 {font-size: 2rem; line-height: 1.2;}
.mbti {font-size: 4.5rem; line-height: 1; color: #B4421F; letter-spacing: .06em;}
</style>
""",
    unsafe_allow_html=True,
)

st.title("Jurusan yang cocok untuk kepribadianmu")
st.write(
    "Jawab 60 pernyataan. Sistem menebak tipe MBTI dari jawabanmu, "
    "lalu mencocokkannya ke tiga jurusan dari dataset."
)

with st.sidebar:
    st.subheader("Kelompok MindTrio")
    st.caption("Ario, Rara, Citra")
    st.markdown(
        "Urutan agen:\n\n1. Validator: cek jawaban\n2. Classifier: tebak tipe MBTI (sklearn)\n"
        "3. Recommender: ambil 3 jurusan\n4. Explainer: tulis penjelasan"
    )
    st.caption("Setiap run tercatat di LangSmith.")

questions = pd.read_csv("dataset/mbti_questionnaire.csv")
LABEL = {-1: "Tidak setuju", 0: "Netral", 1: "Setuju"}
DIMS = {"E/I": "Energi", "S/N": "Informasi", "T/F": "Keputusan", "J/P": "Gaya hidup"}

with st.form("tes"):
    st.caption("Empat bagian, masing-masing 15 pernyataan. Pilihan awal Netral.")
    tabs = st.tabs(list(DIMS.values()))
    ans = {}
    for tab, dim in zip(tabs, DIMS):
        with tab:
            for q in questions[questions.dimension == dim].itertuples():
                ans[q.id] = st.radio(
                    f"{q.id}. {q.question}", (-1, 0, 1), index=1,
                    format_func=LABEL.get, horizontal=True, key=f"q{q.id}",
                )
    submitted = st.form_submit_button("Lihat hasil", type="primary", use_container_width=True)

if submitted:
    with st.spinner("Memproses jawabanmu"):
        state = build_graph().invoke({"answers": [ans[i] for i in sorted(ans)]})

    if state.get("error"):
        st.warning(state["explanation"])
        st.stop()

    st.divider()
    left, right = st.columns([1, 1], vertical_alignment="bottom")
    left.caption("Tipe kepribadian")
    left.markdown(f'<div class="mbti">{state["mbti_type"]}</div>', unsafe_allow_html=True)
    right.metric("Keyakinan model", f"{state['mbti_confidence']:.0%}")

    st.subheader("Tiga jurusan yang cocok")
    for i, m in enumerate(state["majors"], 1):
        with st.container(border=True):
            st.markdown(f"**{i}. {m['major']}**")
            st.progress(m["confidence"], text=f"Kecocokan {m['confidence']:.0%}")
            st.caption(m["reasoning"])

    st.subheader("Penjelasan")
    st.write(state["explanation"])

    with st.expander("Peluang lima tipe teratas"):
        st.bar_chart(pd.Series(state["mbti_scores"]).nlargest(5), color="#B4421F")

    with st.expander("Diagram alur agen", expanded=True):
        if os.path.exists("outputs/graph.png"):
            st.image("outputs/graph.png")
        else:
            st.code(build_graph().get_graph().draw_mermaid())
