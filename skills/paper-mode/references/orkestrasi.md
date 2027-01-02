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


## Kontrak eksperimen metode dan mutu bukti (harness v2)

Kunci pertanyaan, versi protokol/naskah, satu masalah mutu, dataset/pencarian sah, evaluator, unit/denominator, ambang dan waktu sebelum membuat kandidat. Eksperimen ini untuk kualitas proses, bukan mengejar p-value, hasil positif, atau memilih sumber yang mendukung saja.

- Pilih satu hal terukur, seperti klaim tanpa sumber terbuka, kesalahan DOI, ekstraksi tidak cocok, atau hitungan tidak reproducible. Reproduksi kesalahan persis, perbaiki minimal, bandingkan pada sumber/fixture yang sama dan jalankan cek regresi. Data sintetis tidak boleh diklaim sebagai data penelitian.
- Perubahan kata kunci, database, rentang tahun, kriteria, dataset, outcome atau definisi konstruk setelah melihat hasil bukan pembandingan langsung: catat sebagai amendemen atau analisis eksploratif dengan persetujuan penulis yang relevan. Jangan mengubah hipotesis demi signifikansi, membuang hasil negatif, menghitung studi ganda, atau menyamakan DOI valid dengan indeks Scopus/WoS.
- Jika konstruk ambigu, selesaikan definisi berdasarkan sumber dan penulis; catat keputusan metode yang penting. AI bukan penilai manusia dan tidak mengisi kolom penilai manusia. Data/log sensitif tetap privat.
- Receipt: versi awal/kandidat, protokol/evaluator, data pembanding, hasil sebelum/sesudah, durasi, cek wajib, keputusan dan batas. Pertahankan hanya revisi privat yang memenuhi kriteria tetap dan tidak mengubah batas keras. Hasil negatif tetap dicatat; bukti tidak sebanding → tahan klaim. Tidak mengubah izin etik, pengiriman, publikasi, penulis atau gerbang persetujuan.

Uji meja: denominator berubah → tidak sebanding; artikel hanya abstrak → status bacaan terbatas; DOI ditemukan namun indeks belum diverifikasi → unknown; cek bentuk lulus tetapi sumber hilang → hold; perubahan protokol setelah hasil → amendemen, bukan konfirmasi; sitasi lebih akurat pada corpus tetap dan cek lolos → kandidat internal, bukan bukti publikasi diterima.


Conceptual sources: [Karpathy – autoresearch](https://github.com/karpathy/autoresearch/blob/master/program.md), [Pocock – TDD](https://github.com/mattpocock/skills/blob/main/skills/engineering/tdd/SKILL.md), [diagnosing-bugs](https://github.com/mattpocock/skills/blob/main/skills/engineering/diagnosing-bugs/SKILL.md), and [skill catalog](https://github.com/mattpocock/skills). No upstream executable or runtime installation. Desk examples are hypothetical, not executed tests.

## Engineering performance contract (harness v3)

Apply this to engineering and tooling work, not to the creative or research objective itself. Do the hard, correct thing: reproduce the real failure, profile before optimizing, identify its root cause, make the smallest coherent fix, and verify the original regression. Do not hide slow code behind cache, longer timeouts, caps or retries. Keep security controls, resource limits, required deadlines, reliability safeguards and legitimate architecture-driven caching intact; each has a purpose independent of the benchmark.

- **Hot path or scale:** establish a reproducible representative workload and baseline (latency/throughput, p50/p95, CPU/memory, or frame time as applicable). Record hardware/runtime, input size, warm/cold conditions and repeated runs. Estimate a useful upper/lower bound from measured or documented bandwidth, cycles, cores, I/O or frame budget (e.g. 60 fps affords 16.67 ms per frame, not all available to one subsystem). Identify the gap and its actual bottleneck; do not promise theoretical peak on shared hardware.
- Freeze the workload, correctness checks, safety/privacy, quality threshold and time/cost budget. Iterate one hypothesis at a time in an isolated candidate. Measure against the same baseline, retaining only meaningful repeatable gains with all regression gates passing. Report noise and uncertainty; revert slower or unsafe candidates. Stop at diminishing returns, budget, or an externally blocked dependency; record the gap and next hypothesis rather than looping indefinitely.
- **Cold path or small bugfix:** use a minimal failing regression and a simple fix. No speculative profiling, new abstraction or optimization if there is no demonstrated material bottleneck.
- **Receipt:** problem, baseline and candidate revision, workload, bottleneck and bound (or not applicable), before/after metrics and units, repeatability, correctness checks, verdict KEEP/ROLLBACK/UNVERIFIED and next step. A missing measurement is never a performance win; an optimization cannot bypass the existing approval gate.

For non-engineering work, transfer the discipline of root-cause analysis and comparable evidence, not hardware targets. Do not confuse throughput with quality.

Desk checks (reasoning examples, not executed benchmarks): increasing a timeout without fixing latency → not a performance improvement; removing a rate/security limit to improve a benchmark → reject; faster median with failed correctness or unacceptable tail/memory regression → rollback; reproducible improvement on equal workload with mandatory gates passing → keep candidate; a one-off cold bug with a correct minimal fix → no additional optimization.

For paper-mode, profile extraction/deduplication or analysis scripts on a frozen corpus; no skipped records, changed inclusion criteria, or fabricated evidence to increase throughput.
