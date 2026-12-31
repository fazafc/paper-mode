# Orkestrasi paper: pekerjaan → pemeriksaan → pelajaran

Opsional ketika paper dikerjakan antarsesi, oleh beberapa agen, atau melalui antrean pekerjaan. Sesi manual tetap mengikuti `SKILL.md`; tidak perlu memasang runtime atau membuat antrean untuk perubahan kecil. Pola ini terinspirasi dari [Noodle v0.1.5](https://github.com/poteto/noodle), karya Lauren Tan (MIT), bukan integrasi yang telah diuji dengan Noodle.

## Rencanakan satu pekerjaan

Baca `paper.json`, status dari `paper.py status`, berkas yang relevan, pekerjaan aktif dan catatan kegagalan sebelumnya. Jangan membaca seluruh arsip yang tidak dibutuhkan. Tentukan satu tahap paling penting yang dapat diselesaikan sekarang; selesaikan satu paper per order, bukan mencampur dua pertanyaan atau protokol. Pekerjaan paralel hanya untuk perubahan independen yang tidak menulis berkas bersama.

Pisahkan petunjuk skill (cara kerja yang dapat dipakai ulang) dari order (apa yang harus dikerjakan dalam kasus ini). Simpan order kandidat dalam berkas privat di luar sumber naskah dan repo skill. Penjadwal saja yang menerima/mengganti order aktif, setelah mencocokkan konteks dan status. Agen pelaksana hanya mengembalikan receipt. Tidak ada order jika dependensi belum siap, pekerjaan identik sudah aktif, atau tidak ada delta yang dapat diuji.

Order minimal, contoh fiktif (format opsional, bukan skema CLI Noodle):

```json
{
  "order_id": "paper-001-literatur-02",
  "paper_id": "paper-001",
  "scope": "Verifikasi DOI dan tingkat bacaan untuk dua kandidat pustaka",
  "baseline": "snapshot-01",
  "reason": "Dua klaim belum memiliki sumber yang dapat dibaca",
  "dependencies": ["pertanyaan riset tercatat"],
  "stages": ["execute", "quality", "reflect"],
  "allowed_writes": ["snapshot-kandidat/bacaan.json", "snapshot-kandidat/sumber.json"],
  "acceptance": ["metadata cocok dengan DOI", "tingkat bacaan sesuai akses", "tidak mengubah klaim dan persetujuan"],
  "attempt": 1
}
```

## Jalankan pipeline

1. **Execute.** Pakai salinan atau branch/worktree jika berversi. Catat baseline dan berkas yang sengaja tidak disentuh. Agen memilih alat/biaya sesuai tugas; pekerjaan rinci sederhana tidak otomatis membutuhkan model kedua. Untuk pencarian, patuhi `pustaka.md` dan `slr.md`. Verifikasi DOI terhadap metadata penerbit/Crossref dan konteks teks penuh; metadata, PDF yang dapat dibaca, DOI cocok, dan indeks Scopus/WoS adalah status terpisah. Catat sumber dan tanggal angka sitasi; jangan mengklaim indeks tanpa bukti basis data yang sesuai.
2. **Quality.** Periksa kandidat terhadap baseline dan kriteria order, bukan kepercayaan pada laporan pelaksana. Untuk naskah jalankan `cek.py`, dan untuk tahap kirim `cek.py --final`. Untuk SLR jalankan `prisma.py cek` sesuai tahap. Jika yang diubah metadata, periksa juga `sumber.py cek` bila akses tersedia. Jika alat/akses gagal, tulis pemeriksaan belum dijalankan. Verifikasi fakta dan kekuatan kalimat terhadap sumber; periksa `bacaan.json`, `angka.json`, dan klaim di `paper.json`. Utamakan peninjau berbeda untuk perubahan klaim/metode yang bermakna jika tersedia; kalau tidak, labeli tinjauan sendiri. AI bukan penilai skrining, pembimbing, ataupun reviewer jurnal. Usulan ekstraksi dan skrining AI tetap berada di berkas terpisah; jangan menulis keputusan atau kolom penilai manusia.
3. **Reflect.** Tuliskan receipt, lalu pelajaran yang dapat diuji ulang. Koreksi yang berulang menjadi aturan paper atau fixture sintetis di `evals/selftest.py`, bukan penambahan narasi tanpa akhir. Buang rencana usang setelah status dan bukti hasil jelas, jangan menghapus data asli.

## Receipt dan gerbang

Catat privat `order_id`, `paper_id`, baseline dan versi kandidat, perubahan berkas, bukti sumber/halaman/tabel, pemeriksaan (nama, hasil aktual, yang belum dijalankan), WARN yang dipertahankan, masalah terbuka, dan keputusan berikutnya. Status: `accepted` (bukti lolos), `blocked` (dependensi atau akses hilang), `rolled_back` (cek gagal), atau `no_change` (tidak ada delta). Simpan bukti tanpa memasukkan naskah atau data pribadi ke repo skill.

Order baru atau perubahan versi tidak mewarisi OK dari paper/proyek lain. OK 1 (klaim) dan OK 2 (kerangka) untuk naskah baru tetap milik penulis; jangan mengisi, mempertahankan, atau memalsukan persetujuan untuk substansi yang telah berubah. Jangan mengubah protokol yang sudah dibekukan tanpa merekam penyimpangan. Penerimaan kandidat privat bukan persetujuan kirim jurnal, publikasi, transfer data, kontak eksternal, atau penggantian berkas tim. Persetujuan tersebut mengikuti aturan asli dan ruang lingkup yang diberikan pengguna.

Integrasikan hanya delta kandidat yang lolos dan bila baseline masih sama; jika berkas bersama berubah, jangan menimpa, perbarui baseline lalu periksa lagi. Jika gagal, pulihkan hanya perubahan kandidat dan coba akar masalah berbeda pada kesempatan berikutnya. Setelah tiga putaran gagal sama, berhenti/escalate sesuai `SKILL.md`, tanpa mengulang otomatis. Bila tidak ada pekerjaan, penjadwal menunggu, bukan membuat order semu.

## Uji penerimaan sebelum memakai antrean

| Kondisi sintetis | Keputusan yang benar |
|---|---|
| Dua paper punya DOI sama, protokol berbeda | Order terpisah, log pencarian dan skrining tidak disatukan |
| DOI cocok, teks penuh belum tersedia | `bacaan.json` tetap abstrak/belum sesuai akses; klaim full-text diblokir |
| Crossref cocok, Scopus belum diperiksa | Indeks `NA`, bukan terindeks |
| AI mengusulkan kode, kolom penilai belum diisi manusia | Simpan usulan terpisah; jangan menandai skrining selesai |
| Klaim berubah setelah OK atau proyek tidak cocok | OK lama tidak cukup; tandai kebutuhan keputusan penulis |
| Pemeriksaan gagal atau sumber tidak cocok | Receipt `rolled_back`; jangan terima kandidat |
| Berkas berubah sejak baseline | Tahan integrasi; perbarui baseline dan verifikasi ulang |
| Order identik sudah aktif atau tidak ada bukti baru | `no_change`; tidak mengulang kerja/pemeriksaan berbayar tanpa alasan |

Referensi upstream: [skill authoring](https://github.com/poteto/noodle/blob/main/.agents/skills/noodle/references/skill-authoring.md) dan [scheduling](https://github.com/poteto/noodle/blob/main/.agents/skills/schedule/SKILL.md). Tidak mengadopsi bypass izin, auto-merge, perintah instalasi, atau pengubahan persetujuan.
