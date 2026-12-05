import pandas as pd
import streamlit as st

from graph import graph

st.set_page_config(page_title="Lembar pilihan jurusan", layout="wide")
st.html("""
<style>
.block-container {max-width: 960px; padding: clamp(3.25rem, 7vh, 5rem) clamp(1rem, 4vw, 2.5rem) 2rem;}
.st-key-page_header {padding-bottom: 1.25rem; border-bottom: 1px solid color-mix(in srgb, currentColor 20%, transparent);}
.st-key-page_header h1 {font: 500 clamp(1.85rem, 4vw, 2.85rem)/1.12 Georgia, serif; text-wrap: balance;}
.st-key-question_panel {margin-top: .65rem; padding: clamp(.25rem, 1vw, .85rem);}
.st-key-question_panel h2 {font-size: clamp(1.15rem, 2.5vw, 1.4rem);}
.st-key-question_panel .stRadio [data-testid="stWidgetLabel"] p {font-size: clamp(1.12rem, 2.5vw, 1.45rem); line-height: 1.4;}
.stRadio [role="radiogroup"] {flex-wrap: wrap; gap: .35rem .6rem;}
.stRadio [role="radiogroup"] label {min-height: 44px; padding: .35rem .75rem; border: 1px solid color-mix(in srgb, currentColor 22%, transparent); border-radius: .5rem; cursor: pointer;}
.stRadio [role="radiogroup"] label:hover {border-color: currentColor;}
.stRadio [role="radiogroup"] label:has(input:checked) {background: color-mix(in srgb, currentColor 10%, transparent); border-color: currentColor;}
.st-key-question_navigation {margin-top: .25rem; padding-top: .85rem; border-top: 1px solid color-mix(in srgb, currentColor 20%, transparent);}
.st-key-next_question kbd {display: none;}
.stButton button, summary {min-height: 48px;}
.stButton button:enabled, summary {cursor: pointer;}
.stButton button:disabled {cursor: not-allowed; opacity: 0.7;}
.stButton button[kind="primary"]:enabled {background: #244c83; border-color: #244c83; color: #fff;}
.stButton button[kind="primary"]:enabled:hover {background: #17375f; border-color: #17375f;}
.stButton button[kind="primary"]:enabled:active {background: #102846;}
.stButton button:focus-visible {outline: 3px solid #78a7e0; outline-offset: 3px;}
</style>
<script>
if (!window.mbtiEnterHandler) {
  window.mbtiEnterHandler = (event) => {
    if (event.key !== "Enter" || event.repeat || event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
    if (!event.target.closest('.st-key-question_panel input[type="radio"]')) return;
    const next = document.querySelector('.st-key-next_question button');
    if (next && !next.disabled) {
      event.preventDefault();
      next.click();
    }
  };
  document.addEventListener("keydown", window.mbtiEnterHandler, true);
}
</script>
""", unsafe_allow_javascript=True)

LABEL = {-1: "Tidak setuju", 0: "Netral", 1: "Setuju"}
DIMENSIONS = {"E/I": "Energi", "S/N": "Informasi", "T/F": "Keputusan", "J/P": "Gaya hidup"}
questions = pd.read_csv("dataset/mbti_questionnaire.csv")
sections = [list(questions[questions.dimension == dimension].itertuples()) for dimension in DIMENSIONS]
ordered = [(section, i, q) for section, rows in enumerate(sections) for i, q in enumerate(rows)]
answers = st.session_state.setdefault("answers", {})
position = st.session_state.setdefault("question_position", 0)


def save_answer(question_id):
    st.session_state.answers[question_id] = st.session_state[f"q{question_id}"]


def move_question(offset):
    if offset < 0:
        st.session_state.pop("result", None)
    st.session_state.question_position += offset


name = st.session_state.get("participant_name")
with st.container(key="page_header"):
    if position < len(ordered):
        st.title("Lembar pilihan jurusan", anchor=False)
        if name:
            st.write(f"Halo, {name}. Jawab sesuai dirimu, ya.")
            answered = len(answers)
            st.progress(answered / len(ordered), text=f"{answered} dari {len(ordered)} pernyataan terjawab")
    else:
        st.title("Hasil eksplorasi jurusan", anchor=False)
        st.write(f"Halo, {name}. Ini hasil dari jawabanmu.")

if not name:
    with st.container(border=True, key="question_panel"):
        st.subheader("Kenalan dulu", anchor=False)
        st.write("Isi nama panggilanmu sebelum mulai menjawab 60 pernyataan.")
        entered_name = st.text_input("Nama panggilan", max_chars=60, key="name_input", placeholder="Nama kamu")
        if st.button("Mulai kuesioner", type="primary", key="start_questionnaire"):
            if not entered_name.strip():
                st.warning("Isi nama panggilan dulu, ya.")
            else:
                st.session_state.participant_name = entered_name.strip()
                st.rerun()
    st.stop()

if position < len(ordered):
    section, i, question = ordered[position]
    if i + 1 < len(sections[section]):
        next_label = "Soal berikutnya"
    elif section + 1 < len(sections):
        next_label = f"Lanjut ke {list(DIMENSIONS.values())[section + 1]}"
    else:
        next_label = "Lihat hasil"

    with st.container(border=True, key="question_panel"):
        st.header(f"Bagian {section + 1}/{len(sections)} · {DIMENSIONS[question.dimension]}", anchor=False)
        st.caption(f"Pernyataan {i + 1}/{len(sections[section])} di bagian ini")
        options = tuple(LABEL)
        saved = answers.get(question.id)
        selected = st.radio(
            f"**{question.question}**", options, index=options.index(saved) if saved is not None else None,
            format_func=LABEL.get, horizontal=True, key=f"q{question.id}",
            on_change=save_answer, args=(question.id,),
        )
        with st.container(horizontal=True, horizontal_alignment="distribute", key="question_navigation"):
            st.button("Kembali", key="previous_question", disabled=position == 0,
                      on_click=move_question, args=(-1,))
            st.button(next_label, key="next_question", type="primary", disabled=selected is None,
                      on_click=move_question, args=(1,), shortcut="Enter")
    st.stop()

if "result" not in st.session_state:
    if len(answers) != len(ordered):
        st.error("Jawaban belum lengkap. Kembali ke soal terakhir untuk melanjutkan.")
        st.button("Kembali ke soal terakhir", on_click=move_question, args=(-1,))
        st.stop()
    try:
        with st.spinner("Menyiapkan rekomendasi dan ide eksplorasi..."):
            st.session_state.result = graph.invoke({"answers": [answers[i] for i in sorted(answers)]})
    except Exception:
        st.error("Hasil belum berhasil dibuat. Coba lagi atau kembali ke soal terakhir.")
        st.button("Coba lagi")
        st.button("Kembali ke soal terakhir", on_click=move_question, args=(-1,))
        st.stop()

state = st.session_state.result
if state.get("error"):
    st.warning(state["explanation"])
    st.button("Kembali ke soal terakhir", key="previous_question", on_click=move_question, args=(-1,))
else:
    st.header(f"Prediksi tipe MBTI: {state['mbti_type']}")
    st.caption(f"Keyakinan model: {state['mbti_confidence']:.0%}. Ini bukan ukuran kepastian kepribadian.")
    st.subheader("Tiga jurusan untuk dieksplorasi")
    st.write("Buka tiap jurusan untuk melihat alasan dari dataset dan ide untuk mencari tahu lebih lanjut.")
    for major in state["majors"]:
        with st.expander(major["major"]):
            st.markdown(f"**Alasan dalam dataset:** {major['reasoning']}")
            st.caption(f"Skor dari dataset: {major['confidence']:.0%}. Bukan peluang keberhasilan kuliah.")
            st.markdown("**Cara eksplorasi**")
            st.write("Cari kurikulum jurusan ini di situs kampus, lihat contoh tugas mahasiswanya, lalu catat bagian yang menarik buatmu.")
            st.markdown("**Pertanyaan untuk diri sendiri**")
            st.write("Apakah aku tertarik mempelajari topik dan mengerjakan kegiatan di jurusan ini selama beberapa tahun?")
    st.subheader("Ide dan pertimbangan")
    st.write(state["explanation"])
    source = state.get("explanation_source", "template")
    if source == "template":
        st.caption("Penjelasan otomatis tidak tersedia; alasan di atas berasal dari dataset.")
    else:
        st.caption("Contoh dari model AI bersifat saran. Periksa kurikulum dan persyaratan di situs resmi kampus.")
    st.info("MBTI dan skor dataset bukan penentu jurusan. Pertimbangkan juga minat, kemampuan, biaya, dan kurikulum.")


def restart():
    st.session_state.answers = {}
    st.session_state.question_position = 0
    st.session_state.pop("result", None)
    for key in list(st.session_state):
        if key.startswith("q") and key[1:].isdigit():
            del st.session_state[key]


st.button("Mulai tes lagi", key="restart", on_click=restart)
