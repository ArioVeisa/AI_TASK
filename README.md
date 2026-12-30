# MindTrio AI: Lembar pilihan jurusan

Tugas besar AI oleh Ario, Rara, dan Citra. Pengguna mengisi 60 pernyataan. LangGraph mengatur tiga agen yang memprediksi tipe MBTI, mengambil tiga kandidat jurusan, dan menjelaskan hasilnya. Streamlit menampilkan hasil dan ide eksplorasi setelah soal terakhir. Diagram node-edge dapat dilihat di LangSmith Studio.

## Jalankan dari folder proyek

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python train_classifier.py
.venv/bin/python graph.py
.venv/bin/streamlit run app.py --server.address 127.0.0.1
```

Buka <http://localhost:8501>. `graph.py` membuat `outputs/graph.png` jika layanan render Mermaid dapat dijangkau. Jika tidak, Streamlit tetap menampilkan sumber diagram Mermaid.

Untuk diagram interaktif di Studio, jalankan `.venv/bin/langgraph dev --port 2024` dan buka [LangSmith Studio](https://smith.langchain.com/studio/?baseUrl=http://127.0.0.1:2024).

## Tampilan

`landing.py` berisi halaman depan dan karakter tiga agen (Penebak, Pencari, Penjelas). Jawaban pertama di halaman depan ikut terbawa ke kuesioner. Setelah soal terakhir, `relay()` menayangkan ulang kerja ketiga agen memakai jawaban, tipe, dan jurusan asli. Temponya diperlambat, minimal `RELAY_SECONDS` detik. Gaya dan animasi ada di `style.css`. Animasi selalu aktif, kecuali sistem pengguna meminta pengurangan gerak.

## Alur dan hasil

- **Validator:** memastikan ada 60 jawaban bernilai `-1`, `0`, atau `1`. Jika tidak valid, jalur `reject` berhenti tanpa prediksi.
- **Tipe sudah diketahui:** isi `known_type`, misalnya `INTJ`. Validator memeriksa tipenya, lalu langsung ke Agen 2 tanpa Agen 1.
- **Agen 1:** memprediksi MBTI. Jika keyakinan di bawah 10%, misalnya semua jawaban netral, jalur `low_confidence` berhenti tanpa rekomendasi. Pada keyakinan 10% sampai di bawah 50%, Streamlit menandai hasil sebagai perkiraan dan menawarkan dua tipe terdekat lainnya.
- **Agen 2:** mengambil tiga kandidat dari dataset sesuai tipe MBTI.
- **Agen 3:** menjelaskan hasil lewat model kompatibel OpenAI jika dikonfigurasi dan berhasil; jika tidak, memakai template. Sumbernya terlihat di hasil.

Streamlit membedakan jawaban kosong dari Netral. Hasil pengiriman terakhir tetap tampil saat antarmuka dimuat ulang dalam sesi yang sama. Skor jurusan berasal dari dataset, bukan peluang sukses kuliah.

## Model penjelasan dan LangSmith

Isi hanya layanan yang mau dipakai dalam `.env` lokal. Jangan kirim token lewat chat atau commit ke Git.

```dotenv
LLM_BASE_URL=https://rutaau4.abc-tunnel.us/v1
LLM_MODEL=cx/gpt-6-luna
LLM_API_KEY=
LANGSMITH_TRACING=false
LANGSMITH_API_KEY=
LANGSMITH_PROJECT=mbti-mas
```

Isi `LLM_API_KEY` dengan token untuk endpoint tersebut, bukan token LangSmith. Agen 3 mengirim tipe MBTI dan daftar kandidat jurusan, bukan nama atau jawaban kuesioner. Untuk demo LangSmith, set `LANGSMITH_TRACING=true` dengan token baru dan pakai data contoh. Trace dapat menyimpan jawaban dan keluaran. Buka **Tracing → mbti-mas** untuk melihat langkah eksekusi. Diagram struktur ada di Studio atau Streamlit. `.langgraph_api/` adalah penyimpanan lokal Studio, jangan di-commit.

## Evaluasi dan tes

```bash
.venv/bin/python -m unittest discover -s tests
```

Data: [MBTI Rekomendasi Jurusan](https://www.kaggle.com/datasets/naufalgibran98/mbti-rekomendasi-jurusan-berdasarkan-kepribadian), 3.488 baris, 60 fitur jawaban, 16 tipe. Model dipilih dengan validasi silang lima lipatan pada data latih berdasarkan macro-F1, lalu model terpilih diuji pada 698 baris terpisah. Hasil tersimpan di `models/eval_report.txt`. Skor pada dataset ini tidak membuktikan ketepatan pada siswa nyata.

Pembagian demo dan cek akhir ada di [ROADMAP.md](ROADMAP.md), [RARA_PLAN.md](RARA_PLAN.md), dan [CITRA_PLAN.md](CITRA_PLAN.md).
