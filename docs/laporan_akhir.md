# LAPORAN AKHIR UJIAN AKHIR SEMESTER

## Pembangunan Sistem Manajemen Proyek Berbasis PERT, CPM, dan Gantt Chart
### Studi Kasus: Pembangunan Gudang Penyimpanan Hasil Pertanian (`PRJ-001`)

---

| Identitas Dokumen | Keterangan |
|---|---|
| **Mata Kuliah** | Teknik Pemodelan & Simulasi |
| **Program Studi** | Teknologi Informasi |
| **Fakultas** | Fakultas Pertanian, Sains, dan Kesehatan |
| **Institusi** | Universitas Timor |
| **Judul Proyek Sistem** | Sistem Manajemen Proyek PERT, CPM, dan Gantt Chart (`PRJ-001`) |
| **Kelompok / Anggota** | Kelompok [Nomor] — 1. [Nama Anggota 1 / NIM], 2. [Nama Anggota 2 / NIM], 3. [Nama Anggota 3 / NIM], 4. [Nama Anggota 4 / NIM] |
| **Tanggal Penyusunan** | Desember 2026 |

---

## BAB I — PENDAHULUAN

### 1.1 Latar Belakang
Pengelolaan proyek konstruksi maupun proyek pengembangan sistem menuntut ketepatan perencanaan jadwal, pengidentifikasian aktivitas yang berpengaruh langsung terhadap tanggal selesai, serta antisipasi atas ketidakpastian durasi di lapangan. Kesalahan dalam memperkirakan ketergantungan antarpekerjaan atau kelalaian memantau aktivitas tanpa kelonggaran waktu (*slack*) sering menyebabkan keterlambatan proyek dan pembengkakan biaya.

Pada studi kasus **Pembangunan Gudang Penyimpanan Hasil Pertanian** (`PRJ-001`) berukuran $12 \times 24\text{ m}$ yang direncanakan mulai `2026-12-01` hingga target selesai `2027-01-22` (52 hari kalender), terdapat 16 aktivitas saling bergantung mulai dari survei lokasi, perizinan, pekerjaan pondasi, struktur rangka baja, instalasi, hingga uji kelayakan. Mengelola jadwal dan menguji dampak perubahan durasi secara manual berisiko menimbulkan kesalahan hitung dan membutuhkan waktu lama setiap kali ada skenario perubahan.

Oleh karena itu, dibangun sistem manajemen proyek berbasis web menggunakan Python dan Streamlit yang mengintegrasikan metode **Critical Path Method (CPM)**, **Program Evaluation and Review Technique (PERT)**, visualisasi jaringan **Activity on Node (AON)**, **Gantt Chart** otomatis, serta **Simulasi Perubahan Jadwal** lengkap dengan ekspor laporan (PDF, Excel, dan CSV).

### 1.2 Rumusan Masalah
1. Bagaimana memodelkan daftar aktivitas beserta hubungan ketergantungan (*predecessor* dan *successor*) pada proyek Pembangunan Gudang Penyimpanan Hasil Pertanian menjadi jaringan aktivitas (AON) yang valid dan bebas siklus?
2. Bagaimana mengimplementasikan perhitungan **CPM** (*Forward Pass*, *Backward Pass*, *Slack*, dan penentuan jalur kritis) serta **PERT** ($TE$, varians, standar deviasi, nilai $Z$, dan probabilitas selesai tepat waktu) secara otomatis?
3. Bagaimana menghasilkan **Gantt Chart** (*ES–EF* dan *LS–LF*) serta melakukan **simulasi perubahan jadwal** (perpanjangan non-kritis, perpanjangan kritis, percepatan kritis, maupun penundaan waktu mulai) beserta analisis dampaknya?
4. Bagaimana memvalidasi hasil perhitungan otomatis sistem terhadap perhitungan manual agar tidak terjadi selisih?

### 1.3 Tujuan
1. Mengidentifikasi permasalahan penjadwalan dan memodelkan 16 aktivitas proyek pembangunan gudang ke dalam jaringan ketergantungan AON.
2. Mengimplementasikan algoritma perhitungan **CPM** dan **PERT** secara otomatis, tervalidasi, dan konsisten dengan perhitungan manual.
3. Menyajikan visualisasi diagram jaringan AON (*Forward Pass* dan *Backward Pass*) dan **Gantt Chart** yang terhubung langsung dengan hasil perhitungan CPM.
4. Menyediakan fitur **simulasi skenario perubahan durasi dan waktu mulai** untuk mengevaluasi pergeseran jadwal, perubahan *slack*, dan perpindahan jalur kritis, serta menyusun rekomendasi manajerial dalam bentuk laporan terstruktur.

### 1.4 Manfaat
- **Bagi Mahasiswa / Tim Proyek:** Melatih pemahaman algoritmis dan matematis terhadap pemodelan CPM, PERT, Gantt Chart, serta analisis sensitivitas jadwal proyek.
- **Bagi Pengambil Keputusan (Manajer Proyek):** Memudahkan pemantauan aktivitas kritis, pengukuran peluang ketercapaian target waktu ($P \le T$), dan penentuan langkah mitigasi keterlambatan (*crashing* maupun alokasi sumber daya).
- **Secara Akademis:** Menjadi purwarupa perangkat lunak penjadwalan proyek berbasis web yang ringkas, dapat direproduksi, dan teruji otomatis.

### 1.5 Batasan Masalah
1. Studi kasus utama yang dimodelkan adalah **Pembangunan Gudang Penyimpanan Hasil Pertanian** (`PRJ-001`) dengan 16 aktivitas (`A`–`P`), satuan waktu **hari**, tanggal mulai `2026-12-01`, dan target penyelesaian `2027-01-22` ($T = 52\text{ hari}$).
2. Hubungan ketergantungan antarkegiatan menggunakan model *Finish-to-Start* (FS) pada representasi *Activity on Node* (AON) tanpa siklus (*Directed Acyclic Graph*).
3. Analisis biaya langsung (*cost-time trade-off* secara finansial) tidak dimodelkan; percepatan difokuskan pada dampak durasi, *slack*, dan jalur kritis.
4. Probabilitas penyelesaian pada PERT menggunakan pendekatan distribusi normal berdasarkan asumsi *Central Limit Theorem* pada jalur kritis PERT.

---

## BAB II — LANDASAN TEORI

### 2.1 Manajemen Proyek
Manajemen proyek adalah penerapan pengetahuan, keterampilan, alat, dan teknik pada aktivitas proyek untuk memenuhi kebutuhan serta target ruang lingkup, waktu, dan kualitas proyek. Dalam pengendalian waktu (*time management*), perencana proyek perlu menyusun *Work Breakdown Structure* (WBS), menentukan urutan ketergantungan antaraktivitas (*predecessor* dan *successor*), mengestimasi durasi, serta menyusun jadwal induk proyek.

### 2.2 Pemodelan dan Simulasi
**Pemodelan** adalah proses merepresentasikan sistem nyata (dalam hal ini rangkaian pekerjaan proyek dan ketergantungannya) ke dalam bentuk abstraksi matematis atau grafis seperti graf berarah asiklik (*Directed Acyclic Graph* / jaringan AON). **Simulasi** (*what-if analysis*) adalah eksperimen terhadap model tersebut dengan mengubah parameter masukan—seperti memperpanjang durasi aktivitas non-kritis, memperpanjang atau mempercepat aktivitas kritis, maupun mengundur waktu mulai—untuk mengamati dampaknya terhadap perilaku jadwal sebelum keputusan diambil di dunia nyata.

### 2.3 Critical Path Method (CPM)
**CPM** adalah metode penjadwalan deterministik yang menggunakan satu nilai estimasi durasi tetap ($D_i$) untuk setiap aktivitas. Perhitungan CPM terdiri atas dua lintasan:

1. **Forward Pass (Jadwal Paling Awal):**
   - Untuk aktivitas awal (tanpa *predecessor*): $ES_i = 0$ (atau batas waktu mulai minimum bila ditunda).
   - Untuk aktivitas dengan *predecessor*:
     $$ES_i = \max_{p \in \text{Pred}(i)} (EF_p)$$
   - Waktu selesai paling awal:
     $$EF_i = ES_i + D_i$$
   - Durasi total proyek ($T_{\text{proyek}}$):
     $$T_{\text{proyek}} = \max_i (EF_i)$$

2. **Backward Pass (Jadwal Paling Lambat):**
   - Untuk aktivitas akhir (tanpa *successor*): $LF_i = T_{\text{proyek}}$.
   - Untuk aktivitas dengan *successor*:
     $$LF_i = \min_{s \in \text{Succ}(i)} (LS_s)$$
   - Waktu mulai paling lambat:
     $$LS_i = LF_i - D_i$$

3. **Slack Time dan Jalur Kritis:**
   $$\text{Slack}_i = LS_i - ES_i = LF_i - EF_i$$
   Aktivitas dengan $\text{Slack}_i = 0$ merupakan **aktivitas kritis**. Rangkaian aktivitas kritis dari awal hingga akhir proyek membentuk **jalur kritis**, yaitu jalur terpanjang yang menentukan durasi total proyek.

### 2.4 Program Evaluation and Review Technique (PERT)
**PERT** adalah metode probabilistik untuk memodelkan ketidakpastian durasi aktivitas menggunakan tiga estimasi waktu:
- $a$: waktu optimistis (kondisi paling lancar),
- $m$: waktu paling mungkin (*most likely*),
- $b$: waktu pesimistis (kondisi paling terhambat), dengan syarat $0 \le a \le m \le b$.

Rumus perhitungan PERT:
- **Expected Time ($TE_i$):**
  $$TE_i = \frac{a_i + 4m_i + b_i}{6}$$
- **Standar Deviasi ($SD_i$) dan Varians ($V_i$) Aktivitas:**
  $$SD_i = \frac{b_i - a_i}{6}, \qquad V_i = \left(\frac{b_i - a_i}{6}\right)^2$$
- **Expected Duration Proyek ($TE_p$), Varians Proyek ($V_p$), dan Standar Deviasi Proyek ($\sigma_p$):**
  $$TE_p = \sum_{i \in \text{Jalur Kritis PERT}} TE_i, \qquad V_p = \sum_{i \in \text{Jalur Kritis PERT}} V_i, \qquad \sigma_p = \sqrt{V_p}$$
- **Probabilitas Penyelesaian $\le$ Target ($T$):**
  $$Z = \frac{T - TE_p}{\sigma_p}, \qquad P(X \le T) = \Phi(Z)$$

**Asumsi dan Keterbatasan Probabilitas PERT:**
1. Durasi total proyek dianggap berdistribusi normal (*Teorema Limit Pusat*) dengan rata-rata $TE_p$ dan simpangan baku $\sigma_p$.
2. Aktivitas dianggap saling independen dan varians proyek hanya dijumlahkan pada jalur kritis PERT.
3. Jalur non-kritis yang memiliki *slack* kecil dapat berubah menjadi kritis ketika realisasi durasi memanjang, sehingga probabilitas PERT cenderung sedikit optimistis (*merge-event bias*).
4. Estimasi $(a, m, b)$ diasumsikan mendekati distribusi Beta; nilai $TE$ dan $V$ merupakan pendekatan.
5. Jika jumlah aktivitas pada jalur kritis relatif sedikit, aproksimasi distribusi normal menjadi kurang akurat.

### 2.5 Gantt Chart
**Gantt Chart** adalah diagram batang horizontal terhadap sumbu skala waktu yang memvisualisasikan jadwal pelaksanaan setiap aktivitas, aktivitas yang berjalan paralel, durasi, serta pembedaan aktivitas kritis dan non-kritis. Pada sistem ini, Gantt Chart dibangkitkan otomatis dari hasil CPM untuk jadwal paling awal ($\text{Start}_i = ES_i$, $\text{Finish}_i = EF_i$) dan jadwal paling lambat ($\text{Start}_i = LS_i$, $\text{Finish}_i = LF_i$), lengkap dengan visualisasi kelonggaran waktu (*slack*).

### 2.6 Teknologi yang Digunakan
Berdasarkan `requirements.txt` dan arsitektur aplikasi yang dibangun:
- **Python 3** — bahasa pemrograman utama untuk mesin algoritma dan antarmuka.
- **Streamlit (`>=1.67`)** — kerangka aplikasi web interaktif (*dashboard*, formulir CRUD aktivitas, tab diagram, simulasi, dan unduhan laporan).
- **Pandas** — pengolahan tabel aktivitas, hasil CPM/PERT, perbandingan jadwal, dan ekspor CSV.
- **Matplotlib & NumPy** — rendering visualisasi diagram jaringan AON (simpul 4 kuadran warna, panah lurus dan kurva Bézier) serta Gantt Chart.
- **OpenPyXL** — pembentukan buku kerja Excel (`.xlsx`) baik untuk laporan hasil maupun lembar kerja perhitungan manual.
- **ReportLab** — pembentukan dokumen laporan **PDF** terformat secara otomatis dari hasil analisis aktif.
- **JSON** — format penyimpanan portabel data proyek dan aktivitas di direktori `data/`.
- **Pytest** — kerangka pengujian otomatis (`tests/test_engine.py` dan `tests/test_app.py`).

---

## BAB III — METODOLOGI DAN PEMODELAN

### 3.1 Studi Kasus
Studi kasus yang digunakan adalah **Pembangunan Gudang Penyimpanan Hasil Pertanian** (`PRJ-001`):
- **Deskripsi:** Pembangunan gudang penyimpanan hasil pertanian (jagung, kacang, dan hasil kebun) berukuran $12 \times 24\text{ m}$.
- **Tanggal Mulai:** `2026-12-01`
- **Target Penyelesaian:** `2027-01-22` ($T = 52\text{ hari}$)
- **Satuan Waktu:** `hari`
- **Jumlah Aktivitas:** 16 aktivitas (`A` sampai dengan `P`).

### 3.2 Daftar Aktivitas dan Hubungan Ketergantungan
Durasi tetap CPM ($D$) ditetapkan berdasarkan nilai paling mungkin ($m$). Daftar aktivitas lengkap pada `data/sample_project.json`:

| ID | Deskripsi Aktivitas | Predecessor | Successor | $D$ (CPM) | $a$ | $m$ | $b$ | Tipe |
|---|---|---|---|---|---|---|---|---|
| **A** | Survei lokasi dan pengukuran | — | B, C | 3 | 2 | 3 | 5 | Awal |
| **B** | Desain gudang dan RAB | A | D, M | 5 | 4 | 5 | 8 | — |
| **C** | Pengurusan izin bangunan | A | E | 6 | 4 | 6 | 10 | — |
| **D** | Pengadaan material utama | B | F | 4 | 3 | 4 | 7 | — |
| **E** | Pembersihan dan perataan lahan | C | F | 3 | 2 | 3 | 4 | — |
| **F** | Pekerjaan pondasi | D, E | G, L | 7 | 6 | 7 | 10 | — |
| **G** | Struktur rangka baja dan kolom | F | H, I, J | 10 | 8 | 10 | 14 | — |
| **H** | Pemasangan atap | G | K | 5 | 4 | 5 | 8 | — |
| **I** | Pemasangan dinding | G | K, N | 6 | 5 | 6 | 9 | — |
| **J** | Pengecoran lantai gudang | G | N | 5 | 4 | 5 | 7 | — |
| **K** | Instalasi listrik dan penerangan | H, I | N | 4 | 3 | 4 | 6 | — |
| **L** | Instalasi drainase dan air | F | O | 4 | 3 | 4 | 6 | — |
| **M** | Pengadaan rak dan peralatan gudang | B | O | 8 | 6 | 8 | 12 | — |
| **N** | Finishing dan pengecatan | I, J, K | O | 5 | 4 | 5 | 7 | — |
| **O** | Pemasangan rak dan peralatan | L, M, N | P | 3 | 2 | 3 | 5 | — |
| **P** | Uji kelayakan dan serah terima | O | — | 2 | 1 | 2 | 3 | Akhir |

### 3.3 Pemodelan Jaringan AON (*Activity on Node*)
Pada model AON, setiap aktivitas direpresentasikan sebagai simpul lingkaran berempat kuadran:
- **Kiri-atas (Biru):** *Earliest Start* ($ES$)
- **Kanan-atas (Cokelat):** *Earliest Finish* ($EF$)
- **Kiri-bawah (Abu-abu):** *Latest Start* ($LS$)
- **Kanan-bawah (Hijau):** *Latest Finish* ($LF$)
- **Pita Tengah (Kuning):** ID aktivitas dan durasi ($D$ atau $TE$)
- **Label Bawah Simpul:** Nilai *Slack* ($LS - ES$)
- **Penanda Kritis:** Lingkaran merah tebal dan panah tebal menghubungkan aktivitas dengan $\text{Slack} = 0$ serta $ES_v = EF_u$.

Simpul `Start` virtual ditempatkan di kolom awal (`layer = 0`) yang terhubung ke seluruh aktivitas awal (tanpa *predecessor*), sehingga sistem mendukung lebih dari satu aktivitas awal maupun aktivitas akhir. Tata letak simpul diatur berlapis (*layered DAG*) dengan minimasi persilangan (*barycenter*) serta panah lengkung Bézier otomatis apabila garis melompati kolom lain.

### 3.4 Model Perhitungan CPM dan PERT
1. **Validasi Graf:** Sebelum perhitungan dilakukan, `validate_activities()` memeriksa kelengkapan data, duplikasi ID, durasi/estimasi negatif, syarat $a \le m \le b$, keberadaan *predecessor*, *self-dependency*, serta deteksi siklus menggunakan algoritma Kahn (*topological sort*).
2. **Perhitungan CPM & PERT:** Fungsi `cpm()` dan `pert()` memanggil inti `_core(acts, dur, min_start)` yang melakukan *Forward Pass* sesuai urutan topologis, *Backward Pass* pada urutan terbalik, penelusuran semua jalur kritis via DFS, dan perhitungan statistik PERT menggunakan fungsi `math.erf()` untuk $\Phi(Z)$.

### 3.5 Rancangan Sistem
Alur kerja sistem mengikuti diagram alur pada petunjuk UAS:

![Diagram Alur Sistem Manajemen Proyek PERT, CPM, dan Gantt Chart](images/alur_sistem.png)

Secara perangkat lunak, sistem dipecah menjadi empat modul utama agar terstruktur dan mudah diuji:
1. **`engine.py`**: validasi, deteksi siklus, perhitungan CPM/PERT, simulasi (`apply_changes`, `min_start`), perbandingan jadwal (`compare`), narasi pembahasan (`narrative`, `simulation_discussion`), serta penyusunan kesimpulan dan rekomendasi otomatis (`conclusions_and_recommendations`).
2. **`viz.py`**: rendering diagram AON (`network_fig` mode `forward` dan `full`) serta Gantt Chart (`gantt_fig` mode `early` dan `late`).
3. **`report.py`**: pembentukan ekspor laporan Excel (`.xlsx`), PDF (`.pdf`), dan templat lembar kerja manual (`build_manual_template`).
4. **`app.py`**: antarmuka Streamlit dengan **9 menu berurutan pada sidebar**:
   1. `Dashboard`
   2. `Manajemen Proyek`
   3. `Data Aktivitas`
   4. `Jaringan Proyek` *(ditempatkan langsung di bawah Data Aktivitas agar pengguna dapat langsung memverifikasi graf jaringan setelah menginput aktivitas)*
   5. `Analisis CPM`
   6. `Analisis PERT`
   7. `Gantt Chart`
   8. `Simulasi`
   9. `Laporan`

### 3.6 Rancangan Gantt Chart
Gantt Chart dirancang dalam dua tampilan tab:
- **Gantt ES–EF (Jadwal Paling Awal):** menampilkan waktu mulai dan selesai paling awal setiap aktivitas, diurutkan berdasarkan $(ES, \text{ID})$, dengan batang merah untuk aktivitas kritis, biru untuk non-kritis, dan arsiran kelonggaran waktu (*slack*) hingga $LF$.
- **Gantt LS–LF (Jadwal Paling Lambat):** menampilkan batas paling lambat setiap aktivitas dapat dimulai dan diselesaikan tanpa menunda target proyek.

### 3.7 Rancangan Skenario Simulasi
Untuk menguji sensitivitas jadwal terhadap perubahan durasi, dirancang tiga skenario wajib (ditambah skenario ke-4 pada aplikasi untuk menguji penundaan waktu mulai):
1. **Skenario 1 — Perpanjangan Aktivitas Non-Kritis:** Durasi aktivitas `J` (*Pengecoran lantai gudang*, slack awal = 5 hari) diperpanjang dari **5 hari → 8 hari** (masih dalam batas *slack*).
2. **Skenario 2 — Perpanjangan Aktivitas Kritis:** Durasi aktivitas `G` (*Struktur rangka baja dan kolom*, slack = 0) diperpanjang dari **10 hari → 13 hari**.
3. **Skenario 3 — Percepatan Aktivitas Kritis (*Crashing*):** Durasi aktivitas `I` (*Pemasangan dinding*, slack = 0) dipercepat dari **6 hari → 4 hari** (untuk menguji pergeseran jalur kritis ke jalur paralel `H` yang memiliki *slack* = 1).
4. **Skenario Tambahan (Pengunduran Waktu Mulai):** Mengundur waktu mulai aktivitas dengan durasi tetap menggunakan parameter `min_start` (diuji pada `J` diundur ke hari ke-32 dan `D` diundur ke hari ke-10).

---

## BAB IV — IMPLEMENTASI DAN HASIL

### 4.1 Implementasi Aplikasi
Aplikasi diimplementasikan menggunakan Streamlit pada `app.py` dengan integrasi ke `engine.py`, `viz.py`, dan `report.py`:
- **Dashboard:** Menampilkan ringkasan identitas proyek, 4 kartu metrik utama (16 aktivitas, durasi CPM 49 hari, 12 aktivitas kritis, peluang PERT 63,2%), daftar jalur kritis, batang indikator probabilitas PERT, dan pratinjau Gantt Chart awal.
- **Manajemen Proyek:** Form pengubahan identitas proyek, tanggal mulai/target, satuan waktu, serta simpan/muat berkas JSON dari folder `data/` maupun unggahan pengguna.
- **Data Aktivitas:** Form tambah, ubah, dan hapus aktivitas dengan validasi langsung terhadap duplikasi ID, *predecessor* yang dipakai aktivitas lain, durasi negatif, $a \le m \le b$, dan deteksi siklus.
- **Jaringan Proyek:** Menu khusus di bawah *Data Aktivitas* yang menyajikan diagram AON dalam dua tab: *Backward Pass Lengkap (ES, EF, LS, LF)* (dengan opsi tampilkan label *slack*) dan *Forward Pass Paling Awal (ES, EF)*, dilengkapi tombol unduh PNG.
- **Analisis CPM & Analisis PERT:** Menampilkan tabel hasil perhitungan, diagram AON masing-masing metode, validasi durasi jalur kritis terhadap durasi proyek, perbandingan jalur kritis CPM vs PERT, serta penjelasan asumsi PERT.
- **Gantt Chart:** Menampilkan tab *ES–EF* dan *LS–LF*, tabel jadwal terurut, serta ekspor PNG dan CSV.
- **Simulasi & Laporan:** Menjalankan simulasi interaktif (skenario 1–4 maupun kustom), menampilkan pembahasan analisis otomatis, menyimpan skenario ke sesi, dan mengekspor laporan akhir dalam format PDF, Excel, dan CSV.

### 4.2 Hasil Perhitungan CPM
Dari 16 aktivitas proyek `PRJ-001`, perhitungan *Forward Pass* dan *Backward Pass* menghasilkan **durasi total proyek = 49 hari** dengan **12 aktivitas kritis** ($\text{Slack} = 0$) dan 4 aktivitas non-kritis (`M`, `L`, `H`, `J`).

| ID | Aktivitas | Predecessor | $D$ | ES | EF | LS | LF | Tanggal Mulai | Tanggal Selesai | Slack | Kritis |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **A** | Survei lokasi dan pengukuran | — | 3 | 0 | 3 | 0 | 3 | 2026-12-01 | 2026-12-04 | 0 | **Ya** |
| **B** | Desain gudang dan RAB | A | 5 | 3 | 8 | 3 | 8 | 2026-12-04 | 2026-12-09 | 0 | **Ya** |
| **C** | Pengurusan izin bangunan | A | 6 | 3 | 9 | 3 | 9 | 2026-12-04 | 2026-12-10 | 0 | **Ya** |
| **D** | Pengadaan material utama | B | 4 | 8 | 12 | 8 | 12 | 2026-12-09 | 2026-12-13 | 0 | **Ya** |
| **M** | Pengadaan rak dan peralatan gudang | B | 8 | 8 | 16 | 36 | 44 | 2026-12-09 | 2026-12-17 | 28 | Tidak |
| **E** | Pembersihan dan perataan lahan | C | 3 | 9 | 12 | 9 | 12 | 2026-12-10 | 2026-12-13 | 0 | **Ya** |
| **F** | Pekerjaan pondasi | D, E | 7 | 12 | 19 | 12 | 19 | 2026-12-13 | 2026-12-20 | 0 | **Ya** |
| **G** | Struktur rangka baja dan kolom | F | 10 | 19 | 29 | 19 | 29 | 2026-12-20 | 2026-12-30 | 0 | **Ya** |
| **L** | Instalasi drainase dan air | F | 4 | 19 | 23 | 40 | 44 | 2026-12-20 | 2026-12-24 | 21 | Tidak |
| **H** | Pemasangan atap | G | 5 | 29 | 34 | 30 | 35 | 2026-12-30 | 2027-01-04 | 1 | Tidak |
| **I** | Pemasangan dinding | G | 6 | 29 | 35 | 29 | 35 | 2026-12-30 | 2027-01-05 | 0 | **Ya** |
| **J** | Pengecoran lantai gudang | G | 5 | 29 | 34 | 34 | 39 | 2026-12-30 | 2027-01-04 | 5 | Tidak |
| **K** | Instalasi listrik dan penerangan | H, I | 4 | 35 | 39 | 35 | 39 | 2027-01-05 | 2027-01-09 | 0 | **Ya** |
| **N** | Finishing dan pengecatan | I, J, K | 5 | 39 | 44 | 39 | 44 | 2027-01-09 | 2027-01-14 | 0 | **Ya** |
| **O** | Pemasangan rak dan peralatan | L, M, N | 3 | 44 | 47 | 44 | 47 | 2027-01-14 | 2027-01-17 | 0 | **Ya** |
| **P** | Uji kelayakan dan serah terima | O | 2 | 47 | 49 | 47 | 49 | 2027-01-17 | 2027-01-19 | 0 | **Ya** |

### 4.3 Hasil Perhitungan PERT
Dengan menggunakan estimasi tiga waktu $(a, m, b)$, hasil perhitungan PERT untuk setiap aktivitas adalah sebagai berikut:

| ID | $a$ | $m$ | $b$ | $TE$ | Varians ($V$) | $SD$ ($\sigma$) | Slack (TE) | Kritis PERT |
|---|---|---|---|---|---|---|---|---|
| **A** | 2 | 3 | 5 | 3,1667 | 0,2500 | 0,5000 | 0 | **Ya** |
| **B** | 4 | 5 | 8 | 5,3333 | 0,4444 | 0,6667 | 0 | **Ya** |
| **C** | 4 | 6 | 10 | 6,3333 | 1,0000 | 1,0000 | 0,3333 | Tidak |
| **D** | 3 | 4 | 7 | 4,3333 | 0,4444 | 0,6667 | 0 | **Ya** |
| **M** | 6 | 8 | 12 | 8,3333 | 1,0000 | 1,0000 | 29,3333 | Tidak |
| **E** | 2 | 3 | 4 | 3,0000 | 0,1111 | 0,3333 | 0,3333 | Tidak |
| **F** | 6 | 7 | 10 | 7,3333 | 0,4444 | 0,6667 | 0 | **Ya** |
| **G** | 8 | 10 | 14 | 10,3333 | 1,0000 | 1,0000 | 0 | **Ya** |
| **L** | 3 | 4 | 6 | 4,1667 | 0,2500 | 0,5000 | 21,8333 | Tidak |
| **H** | 4 | 5 | 8 | 5,3333 | 0,4444 | 0,6667 | 1,0000 | Tidak |
| **I** | 5 | 6 | 9 | 6,3333 | 0,4444 | 0,6667 | 0 | **Ya** |
| **J** | 4 | 5 | 7 | 5,1667 | 0,2500 | 0,5000 | 5,3333 | Tidak |
| **K** | 3 | 4 | 6 | 4,1667 | 0,2500 | 0,5000 | 0 | **Ya** |
| **N** | 4 | 5 | 7 | 5,1667 | 0,2500 | 0,5000 | 0 | **Ya** |
| **O** | 2 | 3 | 5 | 3,1667 | 0,2500 | 0,5000 | 0 | **Ya** |
| **P** | 1 | 2 | 3 | 2,0000 | 0,1111 | 0,3333 | 0 | **Ya** |

**Ringkasan Probabilitas PERT:**
- **Jalur kritis PERT:** `A → B → D → F → G → I → K → N → O → P`
- **$TE_p$ (Expected Duration Proyek):** **51,3333 hari**
- **Varians Proyek ($V_p$):** **3,8889**
- **Standar Deviasi Proyek ($\sigma_p$):** **1,9720 hari**
- **Target Penyelesaian ($T$):** **52 hari** (`2026-12-01` s.d. `2027-01-22`)
- **Nilai $Z$:** $(52 - 51{,}3333) / 1{,}9720 = \mathbf{0{,}3381}$
- **Peluang selesai $\le 52$ hari:** $\Phi(0{,}3381) = \mathbf{63{,}23\%}$ (kategori **sedang**, di bawah ambang 85%).

**Analisis Perbedaan Jalur Kritis CPM vs PERT:**
Pada CPM, terdapat **dua** jalur kritis paralel yang sama-sama berdurasi 49 hari, yaitu melalui cabang `B → D` ($5 + 4 = 9\text{ hari}$) dan cabang `C → E` ($6 + 3 = 9\text{ hari}$). Namun pada PERT, distribusi estimasi `B` dan `D` memiliki kemiringan kanan lebih besar sehingga $TE(B) + TE(D) = 5{,}3333 + 4{,}3333 = 9{,}6667\text{ hari}$, sedangkan $TE(C) + TE(E) = 6{,}3333 + 3{,}0000 = 9{,}3333\text{ hari}$. Akibatnya, jalur `C → E` memperoleh *slack* PERT sebesar $0{,}3333\text{ hari}$ dan hanya satu jalur (`A → B → D → F → G → I → K → N → O → P`) yang menjadi jalur kritis PERT.

### 4.4 Penentuan Jalur Kritis dan Visualisasi Jaringan Proyek (AON)
Sistem mengidentifikasi dua jalur kritis pada metode CPM yang durasi masing-masingnya tervalidasi sama persis dengan durasi total proyek (**49 hari**):
1. `A → B → D → F → G → I → K → N → O → P` — **Durasi 49 hari**
2. `A → C → E → F → G → I → K → N → O → P` — **Durasi 49 hari**

Visualisasi diagram jaringan AON yang dibangkitkan oleh `viz.py`:

**1. Jaringan AON — Forward Pass (ES & EF):**
![Jaringan AON Forward Pass](images/aon_forward.png)

**2. Jaringan AON — Backward Pass Lengkap (ES, EF, LS, LF, Slack & Jalur Kritis):**
![Jaringan AON Backward Pass](images/aon_backward.png)

**3. Jaringan AON — PERT Forward Pass (ES & EF dari TE):**
![Jaringan AON PERT Forward Pass](images/pert_forward.png)

**4. Jaringan AON — PERT Backward Pass & Jalur Kritis PERT (Durasi = TE):**
![Jaringan AON PERT Backward Pass](images/pert_backward.png)

### 4.5 Hasil Gantt Chart
Gantt Chart dibentuk otomatis langsung dari hasil CPM:

**1. Gantt Chart Jadwal Paling Awal (ES–EF):**
![Gantt Chart ES-EF](images/gantt_es_ef.png)

**2. Gantt Chart Jadwal Paling Lambat (LS–LF):**
![Gantt Chart LS-LF](images/gantt_ls_lf.png)

Aktivitas non-kritis terlihat jelas memiliki batang kelonggaran (*slack*): `M` (28 hari), `L` (21 hari), `J` (5 hari), dan `H` (1 hari), sedangkan aktivitas kritis berjalan berurutan tanpa celah waktu.

### 4.6 Pengujian dan Validasi
#### A. Pengujian Fungsional
Seluruh skenario pengujian fungsional minimum telah diuji pada modul `engine.py`, `viz.py`, `report.py`, dan `tests/test_engine.py`:

| No | Aspek yang Diuji | Hasil Pengujian | Status |
|---|---|---|---|
| 1 | Input data proyek & tanggal target | Validasi ID/nama wajib & `target > start` | Lulus |
| 2 | Input aktivitas, *predecessor* valid/tidak valid | Menolak ID duplikat, kosong, *predecessor* tidak ditemukan | Lulus |
| 3 | Validasi durasi negatif & aturan PERT | Menolak durasi/estimasi $< 0$ serta $a \le m \le b$ yang dilanggar | Lulus |
| 4 | Deteksi hubungan siklus | Menolak *self-loop* dan siklus multi-simpul via `topo_order()` | Lulus |
| 5 | Perhitungan CPM (*multi-start/end*, *multi-path*) | Menghasilkan ES, EF, LS, LF, Slack, dan jalur kritis akurat | Lulus |
| 6 | Perhitungan PERT & probabilitas | Rumus $TE$, varians, SD, $Z$, dan $\Phi(Z)$ sesuai acuan | Lulus |
| 7 | Visualisasi AON & Gantt Chart | Menghasilkan PNG dinamis (`network_fig`, `gantt_fig`) dari data aktif | Lulus |
| 8 | Simulasi perubahan durasi & waktu mulai | Memicu hitung ulang otomatis CPM, PERT, dan Gantt Chart | Lulus |
| 9 | Ekspor laporan (Excel, PDF, CSV) | Menghasilkan `.xlsx`, `.pdf`, `.csv` dari hasil analisis aktif | Lulus |

#### B. Hasil Eksekusi Pengujian Otomatis (`pytest`)
Eksekusi `.\.venv\Scripts\python.exe -m pytest tests/test_engine.py -v` menghasilkan **16/16 pengujian lulus (`16 passed in 15.19s`)**, mencakup pengujian soal contoh UAS, validasi input & siklus, 3 skenario simulasi perubahan durasi, skenario pengunduran waktu mulai, templat lembar kerja manual Excel, serta ekspor Excel/PDF/visualisasi.

#### C. Validasi dengan Perhitungan Manual
1. **Validasi Studi Kasus Gudang (`PRJ-001`):** Perbandingan antara hasil aplikasi dan perhitungan manual pada `docs/perhitungan_manual.md` menunjukkan kecocokan 100% — durasi CPM = **49 hari**, kedua jalur kritis identik, $TE_p = 51{,}3333\text{ hari}$, varians proyek = $3{,}8889$, $\sigma_p = 1{,}9720$, $Z = 0{,}3381$, dan $P(\le 52) = 63{,}23\%$.
2. **Validasi Contoh Dosen (`contoh_rumah_sakit.json`):** Diuji otomatis pada `test_contoh_dosen_cpm_sama_dengan_slide` dan `test_contoh_dosen_pert_variabilitas`. Hasil sistem sama persis dengan slide materi kuliah Meet 6: durasi CPM = **15 hari**, jalur kritis `A → C → E → G → H`, $TE_p = 15{,}0\text{ hari}$, varians proyek = **3,1111**, $\sigma_p = 1{,}7638\text{ hari}$, dan untuk target 18 hari diperoleh $Z = 1{,}7008$ dengan peluang **95,55%**.

### 4.7 Hasil Simulasi Perubahan Jadwal dan Perbandingan
Pada setiap skenario, saat durasi diubah, aplikasi juga menskalakan estimasi $(a, m, b)$ secara proporsional agar hasil PERT ikut diperbarui secara konsisten.

#### Ringkasan Perbandingan Ketiga Skenario Wajib

| Skenario | Perubahan | Durasi CPM Awal → Baru | Selisih | Aktivitas Kritis Awal → Baru | Jalur Kritis Berubah? | $TE_p$ Baru (PERT) | $P(\le 52)$ Baru |
|---|---|---|---|---|---|---|---|
| **Skenario 1** (Non-kritis diperpanjang) | `J`: 5 → 8 hari | 49 → **49 hari** | 0 hari | 12 → 12 | **Tidak** | 51,3333 hari | 63,23% |
| **Skenario 2** (Kritis diperpanjang) | `G`: 10 → 13 hari | 49 → **52 hari** | +3 hari | 12 → 12 | **Tidak** | 54,4333 hari | 12,77% |
| **Skenario 3** (Kritis dipercepat) | `I`: 6 → 4 hari | 49 → **48 hari** | -1 hari | 12 → 12 (`H` menggantikan `I`) | **Ya** (via `H`) | 50,3333 hari | 80,10% |

#### Detail Skenario 1 — Perpanjangan Aktivitas Non-Kritis (`J`: 5 → 8 hari)
- **Perubahan Tabel:** Hanya aktivitas `J` (*Pengecoran lantai gudang*) yang berubah: $EF$ bergeser `34 → 37`, dan *Slack* berkurang `5 → 2 hari`. Status tetap non-kritis.
- **Mengapa durasi proyek tetap:** `J` memiliki *slack* awal 5 hari. Penambahan durasi 3 hari masih berada dalam batas kelonggaran ($3 \le 5$), sehingga $EF_{\text{baru}} = 37$ tidak melampaui $LF_{\text{awal}} = 39$ (yaitu $ES$ dari `N`). Proyek tetap selesai dalam **49 hari**.
- **Jaringan AON Setelah Simulasi 1:**
  ![Jaringan AON Simulasi 1](images/aon_sim1.png)

- **Gantt Chart Setelah Simulasi 1:**
  ![Gantt Chart Simulasi 1](images/gantt_sim1.png)

#### Detail Skenario 2 — Perpanjangan Aktivitas Kritis (`G`: 10 → 13 hari)
- **Perubahan Tabel:** Aktivitas `G` (*Struktur rangka baja dan kolom*) tidak memiliki *slack* ($\text{Slack} = 0$). Keterlambatan +3 hari pada `G` ($EF$: `29 → 32`) langsung mendorong 7 aktivitas penerusnya (`H`, `I`, `J`, `K`, `N`, `O`, `P`) mundur +3 hari. Aktivitas paralel non-kritis `M` dan `L` memperoleh tambahan *slack* +3 hari (`M`: `28 → 31`, `L`: `21 → 24`).
- **Dampak PERT:** Dengan $a, m, b$ diskalakan proporsional ($a=10{,}4; m=13; b=18{,}2$), $TE_p$ melonjak menjadi **54,4333 hari** ($Z = -1{,}1372$) sehingga peluang memenuhi target 52 hari anjlok drastis dari **63,23% → 12,77%**.
- **Jaringan AON Setelah Simulasi 2:**
  ![Jaringan AON Simulasi 2](images/aon_sim2.png)

- **Gantt Chart Setelah Simulasi 2:**
  ![Gantt Chart Simulasi 2](images/gantt_sim2.png)

#### Detail Skenario 3 — Percepatan Aktivitas Kritis (`I`: 6 → 4 hari)
- **Perubahan Tabel:**

| ID | Aktivitas | ES Lama → Baru | EF Lama → Baru | Slack Lama → Baru | Status Lama → Baru |
|---|---|---|---|---|---|
| **H** | Pemasangan atap | 29 → 29 | 34 → 34 | 1 → **0** | Non-kritis → **Kritis** |
| **I** | Pemasangan dinding | 29 → 29 | 35 → 33 | 0 → **1** | Kritis → **Non-kritis** |
| **K** | Instalasi listrik & penerangan | 35 → 34 | 39 → 38 | 0 → 0 | Kritis → Kritis |
| **N** | Finishing dan pengecatan | 39 → 38 | 44 → 43 | 0 → 0 | Kritis → Kritis |
| **O** | Pemasangan rak dan peralatan | 44 → 43 | 47 → 46 | 0 → 0 | Kritis → Kritis |
| **P** | Uji kelayakan & serah terima | 47 → 46 | 49 → 48 | 0 → 0 | Kritis → Kritis |

- **Mengapa proyek hanya maju 1 hari meski `I` dipercepat 2 hari:** Jalur paralel `H` (*Pemasangan atap*, $EF = 34$) sebelumnya hanya memiliki *slack* 1 hari terhadap `I` ($EF = 35$). Saat `I` dipercepat menjadi 4 hari ($EF = 33$), `H` menjadi pembatas baru (*bottleneck*) untuk dimulainya `K` ($ES_K = \max(34, 33) = 34$). Akibatnya, jalur kritis berpindah dari `... → G → I → K → ...` menjadi `... → G → H → K → ...`, durasi proyek menjadi **48 hari**, dan peluang PERT meningkat dari **63,23% → 80,10%**.
- **Jaringan AON Setelah Simulasi 3:**
  ![Jaringan AON Simulasi 3](images/aon_sim3.png)

- **Gantt Chart Setelah Simulasi 3:**
  ![Gantt Chart Simulasi 3](images/gantt_sim3.png)

#### Skenario Tambahan — Pengunduran Waktu Mulai (Durasi Tetap)
Sistem juga menyediakan skenario ke-4 (*Undur waktu mulai aktivitas dengan durasi tetap*):
- Jika **non-kritis `J`** ($ES=29, D=5, \text{Slack}=5$) diundur mulainya ke **hari ke-32**, durasi proyek **tetap 49 hari** dan *slack* `J` tersisa **2 hari**.
  ![Gantt Chart Simulasi 4a](images/gantt_sim4_j.png)
- Jika **kritis `D`** ($ES=8, D=4, \text{Slack}=0$) diundur mulainya ke **hari ke-10**, proyek **mundur 2 hari menjadi 51 hari**, 11 aktivitas terdampak, jalur kritis menyempit ke `D → F → G → I → K → N → O → P`, dan peluang PERT turun menjadi **32,05%**.
  ![Gantt Chart Simulasi 4b](images/gantt_sim4_d.png)

### 4.8 Analisis Menyeluruh
1. **Aktivitas Paling Berpengaruh:** Aktivitas kritis berdurasi panjang dan bervarians besar—khususnya `G` (*Struktur rangka baja dan kolom*, 10 hari, varians 1,00), `F` (*Pekerjaan pondasi*, 7 hari), dan `I` (*Pemasangan dinding*, 6 hari)—paling sensitif memengaruhi tanggal selesai proyek.
2. **Sensitivitas Pergeseran Jalur Kritis:** Aktivitas `H` (*Pemasangan atap*) hanya memiliki *slack* **1 hari**, sedangkan cabang `C → E` pada PERT hanya memiliki *slack* **0,3333 hari**. Artinya, percepatan maupun keterlambatan kecil pada cabang paralel dapat langsung memindahkan jalur kritis.
3. **Dampak Aktivitas Non-Kritis:** Aktivitas dengan *slack* besar seperti `M` (28 hari) dan `L` (21 hari) aman terhadap fluktuasi jadwal wajar, sedangkan `J` (5 hari) dan `H` (1 hari) tetap harus diawasi agar tidak menghabiskan *slack*-nya.
4. **Dukungan Pengambilan Keputusan:** Melalui simulasi Skenario 3, manajer proyek dapat melihat bahwa mempercepat `I` saja sebesar 2 hari tidak efektif penuh karena tertahan oleh `H`; percepatan terpadu (`I` dan `H` secara bersamaan) dibutuhkan apabila ingin mempercepat proyek lebih dari 1 hari dan mengangkat peluang PERT melampaui 85%.

---

## BAB V — PENUTUP

### 5.1 Kesimpulan
1. Sistem Manajemen Proyek berbasis **PERT, CPM, dan Gantt Chart** berhasil dibangun dengan Python dan Streamlit melalui 9 menu terintegrasi, dengan menu **Jaringan Proyek** ditempatkan langsung di bawah **Data Aktivitas** untuk alur pemeriksaan graf yang intuitif.
2. Pada studi kasus **Pembangunan Gudang Penyimpanan Hasil Pertanian (`PRJ-001`)** (16 aktivitas), hasil CPM menunjukkan **durasi total proyek 49 hari** dengan 12 aktivitas kritis pada dua jalur kritis paralel (`A → B → D → F → G → I → K → N → O → P` dan `A → C → E → F → G → I → K → N → O → P`).
3. Analisis **PERT** menghasilkan $TE_p = 51{,}33\text{ hari}$, varians $= 3{,}8889$, standar deviasi $= 1{,}9720\text{ hari}$, dan peluang selesai $\le$ target 52 hari sebesar **63,23%** (kategori sedang). Perbedaan jumlah jalur kritis antara CPM dan PERT disebabkan oleh nilai harapan $TE(B)+TE(D)$ yang lebih besar dari $TE(C)+TE(E)$.
4. Hasil pengujian otomatis (`pytest tests/test_engine.py`, **16/16 lulus**) serta validasi terhadap perhitungan manual studi kasus gudang dan contoh dosen (`contoh_rumah_sakit.json`) menunjukkan hasil sistem **100% sesuai** dengan perhitungan manual.
5. Simulasi perubahan jadwal membuktikan bahwa perpanjangan aktivitas non-kritis dalam batas *slack* (`J`: 5 → 8 hari) tidak mengubah durasi proyek (tetap 49 hari), perpanjangan aktivitas kritis (`G`: 10 → 13 hari) langsung menambah durasi proyek menjadi 52 hari dan menurunkan peluang tepat waktu menjadi 12,77%, sedangkan percepatan aktivitas kritis (`I`: 6 → 4 hari) hanya mempercepat proyek 1 hari (49 → 48 hari) karena perpindahan jalur kritis ke cabang paralel `H`.

### 5.2 Saran
1. **Pengawasan Manajerial:** Prioritaskan pengendalian pada seluruh aktivitas kritis terutama `G`, `F`, dan `I`, serta pantau ketat aktivitas mendekati kritis yaitu `H` (*slack* 1 hari) dan cabang `C → E`.
2. **Strategi Mitigasi (*Crashing*):** Karena peluang memenuhi target 52 hari masih 63,23% ($< 85\%$), disarankan melakukan percepatan terkoordinasi pada `I` dan `H` secara bersamaan atau menambah sumber daya pada pekerjaan struktur `G`.
3. **Pengembangan Sistem Lanjutan:** Pada pengembangan berikutnya dapat ditambahkan modul *CPM Cost-Time Trade-Off* (biaya percepatan per hari), penjadwalan hari kerja kalender (mengecualikan hari libur), serta alokasi kapasitas sumber daya (*resource leveling*).

---

## LAMPIRAN

### Lampiran A — Daftar Berkas Source Code
Seluruh *source code* proyek tersimpan pada direktori utama proyek:
- `app.py` — Antarmuka utama Streamlit (9 menu: Dashboard, Manajemen Proyek, Data Aktivitas, Jaringan Proyek, Analisis CPM, Analisis PERT, Gantt Chart, Simulasi, Laporan).
- `engine.py` — Mesin validasi graf, deteksi siklus, perhitungan CPM, PERT, simulasi (`apply_changes`, `min_start`), perbandingan jadwal, narasi pembahasan, dan kesimpulan/rekomendasi.
- `viz.py` — Pembangkit visualisasi diagram jaringan AON (*Forward Pass* & *Backward Pass*) serta Gantt Chart (`early` & `late`) berbasis Matplotlib.
- `report.py` — Pembangkit ekspor laporan Excel (`.xlsx`), PDF (`.pdf`), dan templat lembar kerja manual (`build_manual_template`).
- `make_sample.py` — Skrip pembangkit data awal studi kasus `data/sample_project.json`.

### Lampiran B — Data Proyek (`data/sample_project.json`)
Ringkasan metadata proyek JSON:
```json
{
  "id": "PRJ-001",
  "name": "Pembangunan Gudang Penyimpanan Hasil Pertanian",
  "description": "Pembangunan gudang penyimpanan hasil pertanian (jagung, kacang, dan hasil kebun) berukuran 12 x 24 m.",
  "start_date": "2026-12-01",
  "target_date": "2027-01-22",
  "unit": "hari"
}
```
Data lengkap 16 aktivitas (`A`–`P`) tersimpan di berkas `data/sample_project.json`.

### Lampiran C — Ringkasan Perhitungan Manual
Langkah demi langkah perhitungan manual *Forward Pass*, *Backward Pass*, tabel CPM, tabel PERT, nilai $Z$, dan tiga skenario simulasi tersimpan lengkap pada:
- `docs/perhitungan_manual.md`
- `docs/perhitungan_manual.xlsx`

### Lampiran D — Diagram AON, Gantt Chart Awal & Setelah Simulasi, serta Slot Screenshot UI
Berkas visualisasi yang dibangkitkan dari sistem tersimpan pada `docs/images/`:
1. `docs/images/alur_sistem.png` — Diagram Alur Sistem.
2. `docs/images/aon_forward.png` — Diagram Jaringan AON Forward Pass CPM (ES & EF).
3. `docs/images/aon_backward.png` — Diagram Jaringan AON Backward Pass lengkap & Jalur Kritis CPM.
4. `docs/images/pert_forward.png` — Diagram Jaringan AON Forward Pass PERT (durasi = TE).
5. `docs/images/pert_backward.png` — Diagram Jaringan AON Backward Pass PERT & Jalur Kritis PERT.
6. `docs/images/gantt_es_ef.png` — Gantt Chart Awal (ES–EF).
7. `docs/images/gantt_ls_lf.png` — Gantt Chart Jadwal Paling Lambat (LS–LF).
8. `docs/images/aon_sim1.png` & `docs/images/gantt_sim1.png` — Jaringan AON & Gantt Chart Setelah Simulasi 1 (`J`: 5 → 8 hari).
9. `docs/images/aon_sim2.png` & `docs/images/gantt_sim2.png` — Jaringan AON & Gantt Chart Setelah Simulasi 2 (`G`: 10 → 13 hari).
10. `docs/images/aon_sim3.png` & `docs/images/gantt_sim3.png` — Jaringan AON & Gantt Chart Setelah Simulasi 3 (`I`: 6 → 4 hari).
11. `docs/images/gantt_sim4_j.png` & `docs/images/gantt_sim4_d.png` — Gantt Chart Simulasi Pengunduran Waktu Mulai (`J → 32` dan `D → 10`).

*(Catatan untuk pengumpulan PDF akhir: tambahkan tangkapan layar tampilan antarmuka Streamlit per menu dengan menjalankan `streamlit run app.py` bila diperlukan pada dokumen presentasi/lampiran cetak).*

### Lampiran E — Bukti Pengujian
Hasil eksekusi pengujian unit dan integrasi (`tests/test_engine.py`):
- Perintah: `.\.venv\Scripts\python.exe -m pytest tests/test_engine.py -v`
- Hasil: **16 passed in 15.19s** (`test_contoh_soal`, `test_multi_start_end_dan_multi_jalur_kritis`, `test_siklus_ditolak`, `test_validasi_input`, `test_pert_rumus`, `test_jalur_kritis_sama_dengan_durasi_proyek_sample`, `test_skenario_nonkritis_kecil_tidak_ubah_durasi`, `test_skenario_kritis_diperpanjang`, `test_skenario_percepatan_jalur_lain_jadi_kritis`, `test_contoh_dosen_cpm_sama_dengan_slide`, `test_contoh_dosen_pert_variabilitas`, `test_lembar_kerja_manual_kolom_hasil_kosong`, `test_lembar_kerja_manual_dengan_kunci`, `test_engine_tidak_lagi_memuat_langkah_hitung_manual`, `test_laporan_excel_pdf_dan_visualisasi`, `test_skenario_undur_waktu_mulai_durasi_tetap`).

### Lampiran F — Pembagian Tugas Anggota Kelompok

| No | Nama Anggota | NIM | Peran & Pembagian Tugas |
|---|---|---|---|
| 1 | [Nama Anggota 1] | [NIM 1] | Pemodelan studi kasus, penyusunan data aktivitas, perhitungan manual CPM & PERT |
| 2 | [Nama Anggota 2] | [NIM 2] | Pengembangan mesin algoritma (`engine.py`) & pengujian otomatis (`tests/`) |
| 3 | [Nama Anggota 3] | [NIM 3] | Pengembangan antarmuka Streamlit (`app.py`) & visualisasi AON/Gantt (`viz.py`) |
| 4 | [Nama Anggota 4] | [NIM 4] | Ekspor laporan (`report.py`), simulasi skenario, penyusunan laporan akhir & presentasi |
