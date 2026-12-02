# PLAN RARA — Enhancement: Graph & Testing

Kode inti sudah jadi (Ario): 3 agen, `graph.py` (bercabang), `app.py` (Streamlit), tracing LangSmith.
Branch: `rara/enhance` -> PR ke `main`.

## Setup
```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python train_classifier.py
# .env (jangan di-push): LANGSMITH_TRACING=true, LANGSMITH_API_KEY=<key sendiri>, LANGSMITH_PROJECT=mbti-mas
```
Cek jalan: `.venv/bin/python graph.py` dan `.venv/bin/langgraph dev --port 2024` (Studio, pakai Chrome/Firefox, bukan Brave).

## Tugas
- [ ] Pelajari `graph.py`: node, edge, conditional edge (`route_after_validate`, `route_after_classify`). Siap jelasin pas responsi.
- [ ] Tes cabang `low_confidence` (sekarang belum pernah kepicu): submit jawaban semua `0` atau acak, lihat hasilnya.
- [ ] Tambah test kecil `test_graph.py`: input valid, input salah (`reject`), confidence rendah.
- [ ] Recommender: tambah opsi jurusan lain kalau confidence rendah (opsional).
- [ ] Screenshot Studio (graph + run) dan trace LangSmith buat laporan.
- [ ] Submit presensi LMS.
