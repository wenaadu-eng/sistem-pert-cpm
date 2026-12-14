# Sistem Manajemen Proyek PERT – CPM – Gantt Chart

UAS Teknik Pemodelan & Simulasi, Prodi Teknologi Informasi, Universitas Timor.
Studi kasus: Pembangunan Gudang Penyimpanan Hasil Pertanian (16 aktivitas). **Ganti dengan studi kasus kelompok Anda** (setiap kelompok harus berbeda).

## Menjalankan

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Struktur

| Berkas                         | Fungsi                                                                                                                                                  |
| ------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `app.py`                       | Antarmuka Streamlit (9 menu: Dashboard, Manajemen Proyek, Data Aktivitas, Jaringan Proyek, Analisis CPM, Analisis PERT, Gantt Chart, Simulasi, Laporan) |
| `engine.py`                    | Validasi, deteksi siklus, mesin CPM/PERT, simulasi, perbandingan, kesimpulan & rekomendasi                                                              |
| `viz.py`                       | Diagram bergaya materi: node AON (ES/EF/LS/LF), Gantt ES-EF dan LS-LF (matplotlib)                                                                      |
| `report.py`                    | Ekspor Excel dan PDF dari hasil analisis sesuai struktur laporan proyek                                                                                 |
| `data/sample_project.json`     | Studi kasus gudang hasil pertanian (16 aktivitas)                                                                                                       |
| `data/contoh_rumah_sakit.json` | Contoh dosen (materi Meet 6) untuk validasi: hasil harus sama dengan slide                                                                              |
| `tests/`                       | Pengujian otomatis (`python -m pytest -q`)                                                                                                              |
| `docs/perhitungan_manual.md`   | Contoh perhitungan manual sebagai acuan pembanding (tidak dipakai aplikasi)                                                                             |

## Cara mengganti studi kasus

Ubah data di menu **Data Aktivitas** (atau edit `make_sample.py` lalu jalankan ulang), lalu **Simpan ke folder data/**.

## Alur pemakaian

1. Manajemen Proyek: isi/ubah info proyek (ID, nama, deskripsi, tanggal mulai, target, satuan waktu).
2. Data Aktivitas: tambah/ubah/hapus aktivitas (validasi ID, predecessor, durasi negatif, siklus).
3. Lihat Analisis CPM, PERT, Jaringan, Gantt.
4. Simulasi: jalankan 3 skenario wajib, klik **Simpan skenario ke laporan**.
5. Laporan: unduh Excel / PDF / CSV.

## Perhitungan manual

Acuan perhitungan manual tersedia pada `docs/perhitungan_manual.md` untuk dicocokkan dengan hasil sistem.
