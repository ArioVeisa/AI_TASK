import time
from pathlib import Path

import pandas as pd
import streamlit as st

import landing
from graph import MIN_CONFIDENCE, graph

st.set_page_config(page_title="MindTrio: lembar pilihan jurusan", layout="wide")
st.html(Path("style.css"))
st.html("""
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
  document.addEventListener("pointermove", (event) => {
    const root = document.documentElement.style;
    root.setProperty("--mx", (event.clientX / innerWidth * 2 - 1).toFixed(2));
    root.setProperty("--my", (event.clientY / innerHeight * 2 - 1).toFixed(2));
  }, {passive: true});
}
</script>
""", unsafe_allow_javascript=True)

LABEL = {-1: "Tidak setuju", 0: "Netral", 1: "Setuju"}
DIMENSIONS = {
    "E/I": ("Energi", "Dari mana tenagamu terisi: keramaian atau waktu sendiri.", ("E", "Ekstrovert"), ("I", "Introvert")),
    "S/N": ("Informasi", "Apa yang lebih dulu kamu lihat: fakta konkret atau kemungkinan.", ("S", "Sensing"), ("N", "Intuition")),
    "T/F": ("Keputusan", "Apa peganganmu saat memilih: logika atau perasaan.", ("T", "Thinking"), ("F", "Feeling")),
    "J/P": ("Gaya hidup", "Bagaimana harimu berjalan: terencana atau mengalir.", ("J", "Judging"), ("P", "Perceiving")),
}
REPLIES = {None: "Pilih yang paling terasa kamu.", -1: "Oke, itu bukan kamu.", 0: "Netral juga jawaban.", 1: "Oke, itu kamu banget."}
LETTERS = dict(pole for _, _, *poles in DIMENSIONS.values() for pole in poles)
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


def start(first_answer=None, own_type=None):
    st.session_state.started = True
    if own_type:
        st.session_state.type_input = own_type
    if first_answer is not None:
        answers[ordered[0][2].id] = first_answer
        st.session_state.question_position = 1

if not st.session_state.get("started"):
    landing.render(DIMENSIONS, ordered[0][2].question, LABEL, start)
    st.stop()

name = st.session_state.get("participant_name")
own_type = st.session_state.get("own_type")
with st.container(key="page_header"):
    st.title("Lembar pilihan jurusan" if position < len(ordered) else "Hasil eksplorasi jurusan", anchor=False)
    if position < len(ordered):
        if name:
            st.write(f"Halo, {name}. Jawab sesuai dirimu, ya.")
            segments = ""
            for n, rows in enumerate(sections):
                done = sum(q.id in answers for q in rows)
                current = ' class="now"' if n == ordered[position][0] else ""
                segments += (f'<div{current}><span>{DIMENSIONS[rows[0].dimension][0]} {done}/{len(rows)}</span>'
                             f'<i><b style="width:{done / len(rows):.0%};--from:{max(done - 1, 0) / len(rows):.0%}"></b></i></div>')
            st.html(f'<div class="segments">{segments}</div>')
    else:
        if own_type:
            st.write(f"Halo, {name}. Ini jurusan untuk tipe {own_type} yang kamu pilih.")
        else:
            st.write(f"Halo, {name}. " + ("Ini hasil dari jawabanmu." if "result" in st.session_state else "Tiga agen sedang membaca jawabanmu."))

if not name:
    with st.container(key="workspace"):
        rail, panel = st.columns([2, 3], gap="small")
        with rail, st.container(key="rail_0"):
            st.header("Empat bagian, 60 pernyataan", anchor=False)
            st.html(landing.trio())
            st.html('<ul class="rail-parts">' + "".join(
                f"<li><span>{d[0]}</span><span>{d[2][0]} / {d[3][0]}</span></li>" for d in DIMENSIONS.values()) + "</ul>")
        with panel, st.container(key="question_panel"):
            st.subheader("Kenalan dulu, kamu dipanggil siapa?", anchor=False)
            if st.session_state.get("type_input"):
                st.write("Tipemu sudah dipilih, jadi 60 pernyataan dilewati.")
            elif answers:
                st.write("Jawaban pertamamu sudah tersimpan. Isi nama, lalu lanjut ke pernyataan kedua.")
            else:
                st.write("Namamu hanya dipakai untuk menyapa selama tes ini.")
            entered_name = st.text_input("Nama panggilan", max_chars=60, key="name_input", placeholder="Nama kamu")
            picked = st.selectbox("Tipe MBTI, kalau sudah tahu", landing.TYPES, index=None, key="type_input",
                                  placeholder="Belum tahu, mau tes dulu")
            if st.button("Lihat jurusanku" if picked else "Lanjut ke pernyataan", type="primary", key="start_questionnaire"):
                if not entered_name.strip():
                    st.warning("Isi nama panggilan dulu, ya.")
                else:
                    st.session_state.participant_name = entered_name.strip()
                    if picked:
                        st.session_state.own_type = picked
                        st.session_state.question_position = len(ordered)
                    st.rerun()
    st.stop()

if position < len(ordered):
    section, i, question = ordered[position]
    if i + 1 < len(sections[section]):
        next_label = "Soal berikutnya"
    elif section + 1 < len(sections):
        next_label = f"Lanjut ke {list(DIMENSIONS.values())[section + 1][0]}"
    else:
        next_label = "Lihat hasil"

    title, description, left, right = DIMENSIONS[question.dimension]
    with st.container(key="workspace"):
        rail, panel = st.columns([2, 3], gap="small")
        with rail, st.container(key=f"rail_{section}"):
            st.header(title, anchor=False)
            st.html(f'<div class="rail-letters" aria-hidden="true">{left[0]}<small>atau</small>{right[0]}</div>')
            st.html(f'<p class="rail-note">{description}</p>')
            with st.container(horizontal=True, vertical_alignment="center", key="companion"):
                st.html(landing.bot("penebak"), width="content")
                st.html(f'<p class="bubble">{REPLIES[answers.get(question.id)]}</p>', width="content")
        with panel, st.container(key="question_panel"):
            st.caption(f"Pernyataan {i + 1} dari {len(sections[section])} di bagian {title}")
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

CLEAR_CONFIDENCE = 0.5  # di bawah ini hasil tetap tampil, tetapi disebut perkiraan

if "result" not in st.session_state:
    if not own_type and len(answers) != len(ordered):
        st.error("Jawaban belum lengkap. Kembali ke soal terakhir untuk melanjutkan.")
        st.button("Kembali ke soal terakhir", on_click=move_question, args=(-1,))
        st.stop()
    progress = st.empty()
    try:
        answer_list = [answers[i] for i in sorted(answers)]
        request = {"known_type": own_type} if own_type else {"answers": answer_list}
        result, shown_at = {}, None
        for event in graph.stream(request, stream_mode="updates"):
            for node, update in event.items():
                result.update(update)
                if node == "recommender":
                    progress.html(landing.relay(result, answer_list, own_type))
                    shown_at = time.monotonic()
        if shown_at is not None:
            time.sleep(max(0, landing.RELAY_SECONDS - (time.monotonic() - shown_at)))
        st.session_state.result = result
        st.rerun()
    except Exception:
        progress.empty()  # estafet menutup seluruh layar, jadi harus hilang supaya pesan ini terlihat
        st.error("Hasil belum berhasil dibuat. Coba lagi atau kembali ke soal terakhir.")
        st.button("Coba lagi")
        st.button("Kembali ke soal terakhir", on_click=move_question, args=(-1,))
        st.stop()

def choose_type(mbti):
    st.session_state.own_type = mbti
    st.session_state.pop("result", None)

def change_type():
    previous = st.session_state.pop("own_type")
    st.session_state.pop("result", None)
    if len(answers) != len(ordered):
        st.session_state.type_input = previous
        st.session_state.name_input = st.session_state.pop("participant_name")
        st.session_state.question_position = len(answers)

def show_lean():
    rows = ""
    for section_rows in sections:
        title, _, left, right = DIMENSIONS[section_rows[0].dimension]
        values = [answers[q.id] for q in section_rows]
        counts = ", ".join(f"{label} {values.count(value)}" for value, label in reversed(LABEL.items()))
        # Semua pernyataan condong ke huruf kiri, jadi "setuju" menggeser titik ke kiri.
        rows += landing.pole_row(title, counts, left, right, f"{50 - 50 * sum(values) / len(values):.0f}%")
    st.html(f'<section><ul class="poles lean">{rows}</ul></section>')

def restart():
    st.session_state.pop("own_type", None)
    st.session_state.answers = {}
    st.session_state.question_position = 0
    st.session_state.pop("result", None)
    for key in list(st.session_state):
        if key.startswith("q") and key[1:].isdigit():
            del st.session_state[key]


state = st.session_state.result
st.html(landing.finish(own_type))
if state.get("error"):
    with st.container(horizontal=True, vertical_alignment="center", key="result_banner"):
        st.html(f'<div class="unsure">{landing.bot("penebak")}</div>', width="content")
        with st.container():
            st.header("Tipemu belum kebaca", anchor=False)
            st.write(f"Keyakinan model {state['mbti_confidence']:.0%}, batas minimalnya {MIN_CONFIDENCE:.0%}. "
                     "Jawabanmu hampir semuanya netral atau saling meniadakan.")
    with st.container(key="result_body"):
        st.subheader("Tetap mau lihat jurusan?", anchor=False)
        st.selectbox("Pilih tipe yang paling terasa kamu", landing.TYPES, index=None, key="fallback_type",
                     placeholder="Pilih tipe MBTI", on_change=lambda: choose_type(st.session_state.fallback_type))
        st.subheader("Posisi jawabanmu", anchor=False)
        st.write("Titik di tengah berarti jawabanmu belum condong ke salah satu sisi. Beberapa jawaban yang lebih tegas sudah cukup untuk menggesernya.")
        show_lean()
        with st.container(horizontal=True):
            st.button("Mulai tes lagi", key="restart", type="primary", on_click=restart)
            st.button("Kembali ke soal terakhir", key="previous_question", on_click=move_question, args=(-1,))
    st.stop()
else:
    estimate = not own_type and state["mbti_confidence"] < CLEAR_CONFIDENCE
    result_label = "Tipe pilihanmu" if own_type else "Perkiraan tipe MBTI" if estimate else "Prediksi tipe MBTI"
    with st.container(key="result_banner"):
        st.header(f"{result_label}: {state['mbti_type']}", anchor=False)
        letters = "".join(f'<div style="--i:{i}"><strong>{letter}</strong><span>{LETTERS[letter]}</span></div>'
                          for i, letter in enumerate(state["mbti_type"]))
        st.html(f'<div class="type-reveal" aria-hidden="true"><div class="type-letters">{letters}</div>'
                f'{landing.trio()}{landing.CONFETTI}</div>')
        if own_type:
            st.caption("Tipe ini kamu pilih sendiri, bukan hasil prediksi model.")
        elif estimate:
            st.caption(f"Keyakinan model: {state['mbti_confidence']:.0%}. Banyak jawabanmu netral atau berimbang, jadi anggap ini perkiraan awal.")
        else:
            st.caption(f"Keyakinan model: {state['mbti_confidence']:.0%}. Ini bukan ukuran kepastian kepribadian.")
    with st.container(key="result_body"):
        st.subheader("Tiga jurusan untuk dieksplorasi", anchor=False)
        st.write("Buka tiap jurusan untuk melihat alasan dari dataset dan ide untuk mencari tahu lebih lanjut.")
        for rank, major in enumerate(state["majors"]):
            with st.expander(major["major"], expanded=rank == 0):
                st.markdown(f"**Alasan dalam dataset:** {major['reasoning']}")
                st.caption(f"Skor dari dataset: {major['confidence']:.0%}. Bukan peluang keberhasilan kuliah.")
                st.markdown("**Cara eksplorasi**")
                st.write("Cari kurikulum jurusan ini di situs kampus, lihat contoh tugas mahasiswanya, lalu catat bagian yang menarik buatmu.")
                st.markdown("**Pertanyaan untuk diri sendiri**")
                st.write("Apakah aku tertarik mempelajari topik dan mengerjakan kegiatan di jurusan ini selama beberapa tahun?")
        if estimate:
            scores = state["mbti_scores"]
            st.subheader("Kurang terasa seperti kamu?", anchor=False)
            st.write("Ini dua tipe terdekat lainnya. Titik di bawah menunjukkan sisi mana yang jawabannya masih berimbang.")
            with st.container(horizontal=True):
                for mbti in sorted(scores, key=scores.get, reverse=True)[1:3]:
                    st.button(f"Lihat jurusan {mbti} ({scores[mbti]:.0%})", key=f"choose_{mbti}",
                              on_click=choose_type, args=(mbti,))
            show_lean()
        st.subheader("Ide dan pertimbangan", anchor=False)
        st.write(state["explanation"])
        source = state.get("explanation_source", "template")
        if source == "template":
            st.caption("Penjelasan otomatis tidak tersedia; alasan di atas berasal dari dataset.")
        else:
            st.caption("Contoh dari model AI bersifat saran. Periksa kurikulum dan persyaratan di situs resmi kampus.")
        st.info("MBTI dan skor dataset bukan penentu jurusan. Pertimbangkan juga minat, kemampuan, biaya, dan kurikulum.")

with st.container(horizontal=True):
    st.button("Mulai tes lagi" if len(answers) == len(ordered) else "Isi 60 pernyataan", key="restart", on_click=restart)
    if own_type:
        st.button("Kembali ke hasil tes" if len(answers) == len(ordered) else "Ganti tipe", key="change_type", on_click=change_type)
