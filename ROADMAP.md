# MindTrio AI: status pengerjaan

**Anggota:** Ario, Rara, Citra. **Studi kasus:** rekomendasi jurusan dari kuesioner MBTI.

## Kode proyek

- [x] Dataset kuesioner Indonesia (60 pernyataan) dan dataset pelatihan.
- [x] Model klasifikasi dengan pemilihan lewat validasi silang dan evaluasi sekali pada data uji.
- [x] Tiga agen: prediksi MBTI, rekomendasi jurusan, dan penjelasan.
- [x] LangGraph dengan jalur normal, penolakan input, dan keyakinan rendah.
- [x] Streamlit: progres jawaban, hasil otomatis dalam sesi, dan ide eksplorasi.
- [x] Diagram node-edge tersedia di LangSmith Studio.
- [x] Tes otomatis graph dan Streamlit. Petunjuk lokal di [README.md](README.md).

## Cek sebelum demo

- [ ] **Ario:** cabut token LangSmith yang pernah dibagikan, pasang token baru di `.env`, dan cek trace menggunakan input contoh.
- [ ] **Rara:** buka Studio; demonstrasikan jalur normal, input tidak valid, dan keyakinan rendah.
- [ ] **Citra:** verifikasi model `cx/gpt-6-luna` dengan token penyedia dan jalankan demo Streamlit. UI harus membedakan model dari template.
- [ ] **Semua:** cek status presensi di LMS masing-masing.

Demo pakai 60 jawaban. Tidak ada rencana CLI terpisah atau kuesioner 12 soal.
