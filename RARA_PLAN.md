# Rara: demo graph dan pengujian cabang

Ikuti setup di [README.md](README.md). Jalankan `.venv/bin/python -m unittest discover -s tests` lalu buka LangSmith Studio.

- [ ] Input 60 jawaban valid dari dataset: tunjukkan `classifier`, `recommender`, dan `explainer`.
- [ ] Input `[1, 2, 3]`: tunjukkan `validator` lalu `reject`.
- [ ] Input 60 nilai `0`: tunjukkan `low_confidence` tanpa rekomendasi.
- [ ] Cocokkan diagram dengan trace eksekusi dan jelaskan bedanya. Pakai jawaban contoh untuk tracing.
- [ ] Cek presensi di LMS.
