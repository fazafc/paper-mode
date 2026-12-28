# Tinjauan pustaka sistematis (SLR)

Pakai bersama `mulai.md` dan `pustaka.md`. PRISMA 2020 adalah panduan pelaporan, bukan bukti bahwa metodenya kuat.

1. `paper.py mulai <folder> slr`, lalu `prisma.py mulai <folder>`. Satu folder per SLR. Dua SLR yang bertetangga tidak berbagi log, walau DOI-nya boleh sama.
2. **Gerbang kebaruan.** Buat `kebaruan.md`: tabel SLR terdahulu (tahun, basis data, rentang, populasi, kerangka, jumlah studi, celah) melawan rancangan ini, dengan sumber tiap sel. Kalau SLR lama sudah menjawab pertanyaannya, ubah pertanyaannya. Mengganti negara atau judul saja bukan kebaruan.
3. **Protokol** di `protokol.md`, dibekukan sebelum pencarian: pertanyaan, basis data, kueri, rentang, bahasa, kriteria masuk dan keluar, cara menilai mutu, cara sintesis. Perubahan sesudahnya dicatat sebagai penyimpangan bertanggal. Jangan mengarang nomor registrasi.
4. **Uji kueri** terhadap artikel kunci yang seharusnya tertangkap. Yang lolos dari kueri berarti kuerinya diperbaiki, bukan artikelnya diselipkan.
5. **Pencarian** dijalankan di basis data aslinya oleh orang yang punya akses. Simpan ekspor mentahnya. Isi `pencarian.csv`: `basis, tanggal, kueri, filter, jumlah, berkas`. Artikel benih dan snowballing dicatat sebagai `basis` tersendiri dan dilaporkan terpisah.
6. **Skrining** di `skrining.csv`, satu baris per catatan:

| Kolom | Isi |
|---|---|
| `id, doi, judul, asal` | `asal` sama dengan `basis` |
| `duplikat_dari` | id catatan yang dipertahankan |
| `penilai_1, awal_1, penilai_2, awal_2` | dua orang, dinilai terpisah: `ya` atau `tidak` |
| `awal` | putusan setelah beda pendapat diselesaikan |
| `teks_penuh` | `dapat` atau `tidak` |
| `akhir_1, akhir_2, akhir, alasan` | alasan wajib kalau `tidak` |

7. AI boleh mengusulkan, dengan alasan, di berkas terpisah. AI tidak pernah menjadi penilai 1 atau 2, dan kesepakatan antarpenilai tidak dikarang.
8. **Ekstraksi** dari teks penuh dengan halaman atau tabelnya. "Tidak dilaporkan" berbeda dari "teksnya tidak didapat".
9. **Mutu** dinilai dengan alat yang cocok dengan rancangannya. Jumlah sitasi bukan nilai mutu. Survei potong lintang dengan PLS-SEM tetap korelasi.
10. **Sintesis.** Pisahkan anteseden, mediator, moderator, hasil, konteks. Tampilkan yang bertentangan dan yang tidak signifikan. Meta-analisis hanya kalau ukuran dan rancangannya sebanding.
11. `prisma.py cek <folder>` mencetak alurnya. Angka itu yang masuk naskah dan diagram, terdaftar di `angka.json` dengan asal `skrining.csv`. Sebelum pencarian resmi, semua angka ditulis `NA`.

**Metadata.** Terdaftar di Crossref bukan berarti terindeks di Scopus atau WoS. Jumlah sitasi selalu disebut bersama sumber dan tanggalnya. Status indeks yang belum dilihat di basis datanya: `NA`.

**Berkas milik tim** tidak diubah tanpa izin. Bekerja di salinan.
