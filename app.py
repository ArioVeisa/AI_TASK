import os

import pandas as pd
import streamlit as st

from graph import build_graph

st.set_page_config(page_title="MBTI → Jurusan", page_icon="🎯", layout="centered")

st.markdown(
    """
<style>
.block-container {max-width: 780px; padding-top: 2rem;}
.hero {padding: 1.4rem 1.6rem; border-radius: 16px; margin-bottom: 1rem;
       background: linear-gradient(135deg,#1e3a8a,#6d28d9); color: #fff;}
.hero h1 {margin: 0; font-size: 1.7rem; color: #fff;}
.hero p {margin: .3rem 0 0; opacity: .85;}
.badge {display:inline-block; font-size: 3rem; font-weight: 800; letter-spacing: .15em;
        padding: .2rem 1.2rem; border-radius: 14px; background:#6d28d9; color:#fff;}
.card {border: 1px solid rgba(128,128,128,.3); border-radius: 12px; padding: .9rem 1.1rem; margin-bottom: .7rem;}
.card b {font-size: 1.05rem;}
.rank {color:#6d28d9; font-weight:800; margin-right:.4rem;}
</style>
<div class="hero"><h1>🎯 Tes Kepribadian → Rekomendasi Jurusan</h1>
<p>3 agen AI bekerja berurutan: Classifier → Recommender → Explainer</p></div>
""",
    unsafe_allow_html=True,
)

with st.sidebar:
    st.markdown("### MindTrio AI")
    st.caption("Ario · Rara · Citra")
    st.markdown("**Alur agen**\n\n1. Validator\n2. Classifier (sklearn)\n3. Recommender\n4. Explainer (Gemini)")
    st.caption("Trace tiap run bisa dilihat di LangSmith.")

questions = pd.read_csv("dataset/mbti_questionnaire.csv")
LABEL = {-1: "Tidak setuju", 0: "Netral", 1: "Setuju"}
DIMS = {"E/I": "Energi", "S/N": "Informasi", "T/F": "Keputusan", "J/P": "Gaya hidup"}

st.write("Jawab jujur sesuai dirimu. Soal dibagi 4 bagian, geser tab untuk lanjut. Default **Netral**.")

with st.form("tes"):
    tabs = st.tabs([f"{d} · {n}" for d, n in DIMS.items()])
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
    answers = [ans[i] for i in sorted(ans)]
    with st.spinner("Agen sedang bekerja..."):
        state = build_graph().invoke({"answers": answers})

    if state.get("error"):
        st.warning(state["explanation"])
        st.stop()

    st.divider()
    c1, c2 = st.columns([1, 2], vertical_alignment="center")
    c1.markdown(f'<span class="badge">{state["mbti_type"]}</span>', unsafe_allow_html=True)
    c2.metric("Keyakinan model", f"{state['mbti_confidence']:.0%}")

    st.subheader("Rekomendasi jurusan")
    for i, m in enumerate(state["majors"], 1):
        st.markdown(
            f'<div class="card"><span class="rank">#{i}</span><b>{m["major"]}</b>'
            f' · kecocokan {m["confidence"]:.0%}<br><small>{m["reasoning"]}</small></div>',
            unsafe_allow_html=True,
        )
        st.progress(m["confidence"])

    st.subheader("Penjelasan")
    st.info(state["explanation"])

    with st.expander("Peluang 5 tipe teratas"):
        top = pd.Series(state["mbti_scores"]).nlargest(5)
        st.bar_chart(top)

    with st.expander("Diagram orkestrasi MAS", expanded=True):
        if os.path.exists("outputs/graph.png"):
            st.image("outputs/graph.png")
        else:
            st.code(build_graph().get_graph().draw_mermaid())
