"""Halaman depan: menjelaskan isi kuesioner sebelum pengguna mulai."""
import streamlit as st

from agents.recommender_agent import MAJOR_OPTIONS, recommend

TYPES = [a + b + c + d for a in "IE" for b in "NS" for c in "TF" for d in "JP"]
AGENTS = {"penebak": "Penebak", "pencari": "Pencari", "penjelas": "Penjelas"}
HEADLINE = "Bingung pilih jurusan? Mulai dari cara kamu berpikir."
FLOATING = ["INTJ", "ENFP", "ISFJ", "ESTP", "INFP", "ENTJ", "ISTP", "ESFJ"]


def bot(kind):
    """Karakter satu agen. Digambar dengan CSS karena st.html membuang SVG."""
    return (f'<div class="bot bot-{kind}" aria-hidden="true"><div class="head"><i class="top"></i><i class="body"></i>'
            '<div class="face"><i class="eye"></i><i class="eye"></i><i class="mouth"></i></div></div></div>')


def trio():
    return '<div class="trio">' + "".join(map(bot, AGENTS)) + "</div>"


def pole_row(name, text, left, right, at="50%"):
    return f"""
        <li><span class="pole">{left[0]}</span>
          <div><h3>{name}</h3><p>{text}</p>
          <p class="scale"><span>{left[1]}</span><i style="--at:{at}"></i><span>{right[1]}</span></p></div>
          <span class="pole pole-end">{right[0]}</span></li>"""


CONFETTI = '<div class="confetti">' + "".join(
    f'<i style="--a:{i * 15}deg;--d:{9 + i * 7 % 13}rem;--i:{i % 4}"></i>' for i in range(24)) + "</div>"


RELAY_SECONDS = 6  # lama minimal estafet, supaya ketiga adegan sempat terlihat


def relay(state, answers, own_type=None):
    """Tayangan ulang kerja tiga agen memakai data asli. Penjelas mengetik sampai penjelasannya jadi."""
    mbti = state["mbti_type"]
    majors = [major["major"] for major in state["majors"]]
    colors = {1: "#ff9c86", 0: "#fff", -1: "#aab5ee"}
    dots = "" if own_type else "".join(
        f'<i style="--i:{i};--a:{i * 137}deg;--d:{7 + i % 6}em;--c:{colors[answer]}"></i>' for i, answer in enumerate(answers))
    slots = ""
    for i, (letter, pair) in enumerate(zip(mbti, ("IE", "NS", "TF", "JP"))):
        other = pair.replace(letter, "")
        reel = "".join(f"<span>{other if k % 2 else letter}</span>" for k in range(7))
        slots += f'<div class="slot"><div class="reel" style="--i:{i}">{reel}</div></div>'
    deck = "".join(f'<span class="major" style="--i:{i};--side:{1 if i % 2 else -1}">{major}</span>'
                   for i, major in enumerate(MAJOR_OPTIONS))
    picks = "".join(f'<span class="major pick" style="--i:{i}">{major}</span>' for i, major in enumerate(majors))
    lines = "".join(f'<p style="--i:{i}">{major}<i style="--l:{i * 2}"></i><i style="--l:{i * 2 + 1}"></i></p>'
                    for i, major in enumerate(majors))
    guess = "Tipemu sudah kamu pilih, aku istirahat dulu." if own_type else f"Paling dekat {mbti}, yakin {state['mbti_confidence']:.0%}."
    scenes = (
        ("penebak", 0, 0 if own_type else 4, "0s" if own_type else "2s", guess,
         "Dilewati" if own_type else "Membaca pola 60 jawabanmu", f'<div class="slots">{slots}</div>'),
        ("pencari", 2.3, 4, "1.9s", f"Ketemu tiga dari {len(MAJOR_OPTIONS)} jurusan.",
         "Mencocokkan jurusan", f'<div class="deck">{deck}{picks}</div>'),
        ("penjelas", 4.6, "infinite", ".2s", "Sip, aku tulis penjelasannya.",
         "Menulis penjelasan", f'<div class="paper">{lines}</div>'),
    )
    agents = "".join(f"""
        <div class="agent{' resting' if own_type and kind == 'penebak' else ''}" aria-hidden="true" style="--t:{at}s;--hops:{hops};--say:{say}">
          <p class="bubble">{text}</p>
          <div class="who"><div class="who-bot"><div class="dots">{dots if kind == 'penebak' else ''}</div>{bot(kind)}</div>
            <p><strong>{AGENTS[kind]}</strong></p><p class="task">{task}</p></div>
          <div class="desk">{desk}</div>
        </div>""" for kind, at, hops, say, text, task, desk in scenes)
    return (f'<div class="relay" role="status"><p class="relay-text">Tipe {mbti}. Jurusan: {", ".join(majors)}. '
            f'Penjelasan sedang ditulis.</p>{agents}</div>')


def finish(own_type=None):
    """Tirai penutup sebelum hasil, sekali jalan lalu membuka halaman."""
    text = (f'<p class="finish-type">{own_type}</p><p>tipe pilihanmu</p>' if own_type
            else '<p class="finish-count"></p><p>pernyataan selesai</p>')
    return (f'<div class="finish" aria-hidden="true">{CONFETTI}{trio()}{text}</div>')


def render(dimensions, first_question, labels, start):
    with st.container(key="hero"):
        with st.container(key="hero_types"):
            st.html("".join(f'<span class="orb orb-{i}" aria-hidden="true">{t}</span>' for i, t in enumerate(FLOATING)))
        with st.container(horizontal=True, vertical_alignment="center", key="hero_nav"):
            st.html("""
            <nav class="nav" aria-label="Bagian halaman">
              <span class="wordmark">MindTrio</span>
              <a href="#isi-tes">Isi tes</a><a href="#proses">Prosesnya</a>
              <a href="#jurusan">Jurusan per tipe</a><a href="#batasan">Batasan</a>
            </nav>""")
            st.button("Mulai tes", key="start_nav", on_click=start)
        words = " ".join(f'<span style="--i:{i}">{word}</span>' for i, word in enumerate(HEADLINE.split()))
        st.html(f"""
        <div class="hero-copy">
          <h1>{words}</h1>
          <p>Jawab 60 pernyataan, lihat prediksi tipe MBTI-mu, lalu bawa pulang tiga jurusan untuk dicari tahu lebih jauh.</p>
        </div>""")
        st.html(trio())
        with st.container(key="hero_card"):
            st.html(f'<div class="hands" aria-hidden="true">{"<i></i>" * 3}</div><p class="card-hint">Pernyataan pertama, langsung jawab di sini</p>'
                    f'<p class="card-question">{first_question}</p>')
            with st.container(horizontal=True, key="hero_answers"):
                for value, label in labels.items():
                    st.button(label, key=f"hero_answer_{value + 1}", on_click=start, args=(value,), width="stretch")
            st.html('<p class="card-hint"><a href="#jurusan">Sudah tahu tipe MBTI-mu? Pilih di sini</a></p>')
        st.html("""
        <div class="hero-number"><p>pernyataan,<br> tanpa jawaban salah</p><strong aria-hidden="true">60</strong></div>""")

    rows = "".join(pole_row(*dimension) for dimension in dimensions.values())
    st.html(f"""
    <section id="isi-tes" class="split">
      <div><h2>Empat sisi dirimu, masing-masing 15 pernyataan</h2>
      <p>Pilih setuju, netral, atau tidak setuju. Gabungan keempat sisi ini membentuk satu dari 16 tipe.</p></div>
      <ul class="poles">{rows}</ul>
    </section>
    <section id="proses" class="process">
      <h2>Yang terjadi setelah soal terakhir</h2>
      <ol>
        <li><h3>Jawaban diperiksa dulu</h3><p>Harus lengkap 60. Kalau belum, proses berhenti di sini. Kalau lengkap, tiga agen bekerja bergantian.</p></li>
        <li>{bot("penebak")}<h3>Penebak memprediksi tipemu</h3><p>Ia membaca pola jawabanmu. Kalau keyakinannya di bawah 50%, hasilnya ditandai sebagai perkiraan. Kalau tipemu sudah kamu pilih sendiri, langkah ini dilewati.</p></li>
        <li>{bot("pencari")}<h3>Pencari mengambil tiga jurusan</h3><p>Dicocokkan dengan tipemu dari dataset berisi {len(MAJOR_OPTIONS)} jurusan.</p></li>
        <li>{bot("penjelas")}<h3>Penjelas menerangkan hasilnya</h3><p>Kamu dapat contoh kegiatan belajar dan pertanyaan untuk menimbang tiap pilihan.</p></li>
      </ol>
    </section>""")

    with st.container(key="explorer"):
        st.html('<h2 id="jurusan">Intip jurusan tiap tipe</h2><p>Sudah tahu tipemu? Pilih di bawah, lalu buka hasil lengkapnya tanpa mengisi 60 pernyataan.</p>')
        picker, result = st.columns([2, 3], gap="large")
        with picker:
            chosen = st.pills("Tipe MBTI", TYPES, default="INTJ", key="type_preview", width="stretch")
        with result:
            if chosen:
                majors = "".join(f"<li><h3>{m['major']}</h3><p>{m['reasoning']}</p></li>" for m in recommend(chosen))
                letters = "".join(f'<span style="--i:{i}">{letter}</span>' for i, letter in enumerate(chosen))
                st.html(f'<div class="preview"><p class="preview-type" aria-label="{chosen}">{letters}</p><ol>{majors}</ol></div>')
                st.button(f"Lihat hasil lengkap {chosen}", key="start_known", type="primary",
                          on_click=start, kwargs={"own_type": chosen})
            else:
                st.html('<p class="preview-empty">Belum ada tipe terpilih. Pilih salah satu untuk melihat tiga jurusannya.</p>')

    st.html("""
    <section id="batasan" class="limits">
      <h2>Ini bahan pertimbangan, bukan keputusan.</h2>
      <div><p>MBTI tidak menentukan kemampuanmu. Skor jurusan berasal dari dataset, bukan peluang sukses kuliah. Cek juga minat, biaya, dan kurikulum di situs resmi kampus.</p>
      <p>Nama panggilanmu tidak dikirim ke model AI. Jawabanmu dapat tercatat di LangSmith saat pelacakan proyek aktif.</p></div>
    </section>""")
    with st.container(key="closing"):
        st.html(trio() + "<h2>Siap jawab 60 pernyataan?</h2>")
        st.button("Mulai kuesioner", key="start_landing", type="primary", on_click=start)
    st.html("""
    <footer class="footer"><span>MindTrio, tugas besar AI oleh Ario, Rara, dan Citra.</span>
    <a href="https://www.kaggle.com/datasets/naufalgibran98/mbti-rekomendasi-jurusan-berdasarkan-kepribadian" target="_blank" rel="noopener">Sumber dataset di Kaggle</a></footer>""")
