# Perhitungan Manual (Studi Kasus: Gudang Hasil Pertanian)

Satuan waktu: hari. Durasi CPM diambil dari nilai m (paling mungkin). Dokumen ini adalah acuan pembanding hasil aplikasi; **setiap anggota kelompok wajib menghitung ulang dengan tangan** dan memahami langkahnya.

## 1. Data aktivitas

| ID | Aktivitas | Predecessor | D | a | m | b |
|---|---|---|---|---|---|---|
| A | Survei lokasi dan pengukuran | - | 3 | 2 | 3 | 5 |
| B | Desain gudang dan RAB | A | 5 | 4 | 5 | 8 |
| C | Pengurusan izin bangunan | A | 6 | 4 | 6 | 10 |
| D | Pengadaan material utama | B | 4 | 3 | 4 | 7 |
| E | Pembersihan dan perataan lahan | C | 3 | 2 | 3 | 4 |
| F | Pekerjaan pondasi | D, E | 7 | 6 | 7 | 10 |
| G | Struktur rangka baja dan kolom | F | 10 | 8 | 10 | 14 |
| H | Pemasangan atap | G | 5 | 4 | 5 | 8 |
| I | Pemasangan dinding | G | 6 | 5 | 6 | 9 |
| J | Pengecoran lantai gudang | G | 5 | 4 | 5 | 7 |
| K | Instalasi listrik dan penerangan | H, I | 4 | 3 | 4 | 6 |
| L | Instalasi drainase dan air | F | 4 | 3 | 4 | 6 |
| M | Pengadaan rak dan peralatan gudang | B | 8 | 6 | 8 | 12 |
| N | Finishing dan pengecatan | I, J, K | 5 | 4 | 5 | 7 |
| O | Pemasangan rak dan peralatan | L, M, N | 3 | 2 | 3 | 5 |
| P | Uji kelayakan dan serah terima | O | 2 | 1 | 2 | 3 |

## 2. CPM

**Forward pass** (ES = max EF predecessor; EF = ES + D)

- A: ES = 0 (aktivitas awal); EF = 0 + 3 = 3
- B: ES = 3 (EF(A)=3); EF = 3 + 5 = 8
- C: ES = 3 (EF(A)=3); EF = 3 + 6 = 9
- D: ES = 8 (EF(B)=8); EF = 8 + 4 = 12
- M: ES = 8 (EF(B)=8); EF = 8 + 8 = 16
- E: ES = 9 (EF(C)=9); EF = 9 + 3 = 12
- F: ES = 12 (EF(D)=12, EF(E)=12); EF = 12 + 7 = 19
- G: ES = 19 (EF(F)=19); EF = 19 + 10 = 29
- L: ES = 19 (EF(F)=19); EF = 19 + 4 = 23
- H: ES = 29 (EF(G)=29); EF = 29 + 5 = 34
- I: ES = 29 (EF(G)=29); EF = 29 + 6 = 35
- J: ES = 29 (EF(G)=29); EF = 29 + 5 = 34
- K: ES = 35 (EF(H)=34, EF(I)=35); EF = 35 + 4 = 39
- N: ES = 39 (EF(I)=35, EF(J)=34, EF(K)=39); EF = 39 + 5 = 44
- O: ES = 44 (EF(L)=23, EF(M)=16, EF(N)=44); EF = 44 + 3 = 47
- P: ES = 47 (EF(O)=47); EF = 47 + 2 = 49

Durasi proyek = max EF = **49 hari**.

**Backward pass** (LF = min LS successor; LS = LF − D; aktivitas akhir LF = 49)

- P: LF = 49 (aktivitas akhir, LF = 49); LS = 49 − 2 = 47
- O: LF = 47 (LS(P)=47); LS = 47 − 3 = 44
- N: LF = 44 (LS(O)=44); LS = 44 − 5 = 39
- K: LF = 39 (LS(N)=39); LS = 39 − 4 = 35
- J: LF = 39 (LS(N)=39); LS = 39 − 5 = 34
- I: LF = 35 (LS(K)=35, LS(N)=39); LS = 35 − 6 = 29
- H: LF = 35 (LS(K)=35); LS = 35 − 5 = 30
- L: LF = 44 (LS(O)=44); LS = 44 − 4 = 40
- G: LF = 29 (LS(H)=30, LS(I)=29, LS(J)=34); LS = 29 − 10 = 19
- F: LF = 19 (LS(G)=19, LS(L)=40); LS = 19 − 7 = 12
- E: LF = 12 (LS(F)=12); LS = 12 − 3 = 9
- M: LF = 44 (LS(O)=44); LS = 44 − 8 = 36
- D: LF = 12 (LS(F)=12); LS = 12 − 4 = 8
- C: LF = 9 (LS(E)=9); LS = 9 − 6 = 3
- B: LF = 8 (LS(D)=8, LS(M)=36); LS = 8 − 5 = 3
- A: LF = 3 (LS(B)=3, LS(C)=3); LS = 3 − 3 = 0

**Tabel hasil CPM**

| ID | D | ES | EF | LS | LF | Slack | Kritis |
|---|---|---|---|---|---|---|---|
| A | 3 | 0 | 3 | 0 | 3 | 0 | Ya |
| B | 5 | 3 | 8 | 3 | 8 | 0 | Ya |
| C | 6 | 3 | 9 | 3 | 9 | 0 | Ya |
| D | 4 | 8 | 12 | 8 | 12 | 0 | Ya |
| M | 8 | 8 | 16 | 36 | 44 | 28 | Tidak |
| E | 3 | 9 | 12 | 9 | 12 | 0 | Ya |
| F | 7 | 12 | 19 | 12 | 19 | 0 | Ya |
| G | 10 | 19 | 29 | 19 | 29 | 0 | Ya |
| L | 4 | 19 | 23 | 40 | 44 | 21 | Tidak |
| H | 5 | 29 | 34 | 30 | 35 | 1 | Tidak |
| I | 6 | 29 | 35 | 29 | 35 | 0 | Ya |
| J | 5 | 29 | 34 | 34 | 39 | 5 | Tidak |
| K | 4 | 35 | 39 | 35 | 39 | 0 | Ya |
| N | 5 | 39 | 44 | 39 | 44 | 0 | Ya |
| O | 3 | 44 | 47 | 44 | 47 | 0 | Ya |
| P | 2 | 47 | 49 | 47 | 49 | 0 | Ya |

**Jalur kritis (slack = 0):**

- A → B → D → F → G → I → K → N → O → P (durasi 49)
- A → C → E → F → G → I → K → N → O → P (durasi 49)

## 3. PERT

TE = (a + 4m + b)/6; Varians = ((b − a)/6)²; σ = √Varians

| ID | a | m | b | TE | Varians | σ | Slack (TE) |
|---|---|---|---|---|---|---|---|
| A | 2 | 3 | 5 | 3.1667 | 0.25 | 0.5 | 0.0 |
| B | 4 | 5 | 8 | 5.3333 | 0.4444 | 0.6667 | 0.0 |
| C | 4 | 6 | 10 | 6.3333 | 1.0 | 1.0 | 0.3333 |
| D | 3 | 4 | 7 | 4.3333 | 0.4444 | 0.6667 | 0.0 |
| M | 6 | 8 | 12 | 8.3333 | 1.0 | 1.0 | 29.3333 |
| E | 2 | 3 | 4 | 3.0 | 0.1111 | 0.3333 | 0.3333 |
| F | 6 | 7 | 10 | 7.3333 | 0.4444 | 0.6667 | 0.0 |
| G | 8 | 10 | 14 | 10.3333 | 1.0 | 1.0 | 0.0 |
| L | 3 | 4 | 6 | 4.1667 | 0.25 | 0.5 | 21.8333 |
| H | 4 | 5 | 8 | 5.3333 | 0.4444 | 0.6667 | 1.0 |
| I | 5 | 6 | 9 | 6.3333 | 0.4444 | 0.6667 | 0.0 |
| J | 4 | 5 | 7 | 5.1667 | 0.25 | 0.5 | 5.3333 |
| K | 3 | 4 | 6 | 4.1667 | 0.25 | 0.5 | 0.0 |
| N | 4 | 5 | 7 | 5.1667 | 0.25 | 0.5 | 0.0 |
| O | 2 | 3 | 5 | 3.1667 | 0.25 | 0.5 | 0.0 |
| P | 1 | 2 | 3 | 2.0 | 0.1111 | 0.3333 | 0.0 |

**Jalur kritis berdasarkan TE:**

- A → B → D → F → G → I → K → N → O → P (TE jalur = 51.3333, varians = 3.8889)

- TEp = 51.3333 hari
- Varians proyek = 3.8889; σp = 1.9720
- Target T = 52 hari (1 Des 2026 s.d. 22 Jan 2027)
- Z = (52 − 51.3333) / 1.9720 = 0.3381
- P(selesai ≤ 52 hari) = Φ(0.34) = **63.23%**

**Analisis perbedaan CPM vs PERT:** CPM memiliki dua jalur kritis (via B-D dan via C-E, keduanya 49 hari). Pada PERT, TE(B)+TE(D) lebih besar daripada TE(C)+TE(E), sehingga hanya jalur via B-D yang kritis. Perbedaan ini wajar karena PERT memakai nilai harapan, bukan durasi tetap.

## 4. Skenario simulasi (perhitungan ulang manual)

1. **Non-kritis**: J 5 → 8 hari. Slack J = 5, sehingga EF J = 37 ≤ LS(N) = 39. Durasi proyek tetap 49; slack J turun menjadi 2.
2. **Kritis diperpanjang**: G 10 → 13 hari. Semua aktivitas setelah G bergeser +3; durasi proyek 52; jalur kritis sama.
3. **Kritis dipercepat**: I 6 → 4 hari. Jalur lewat H (slack 1) kini lebih panjang: G → H → K → N → O → P. Durasi proyek 48; H menjadi kritis, I tidak lagi kritis. Percepatan hanya efektif 1 hari karena slack H = 1 (efek *crashing*).
