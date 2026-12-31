---
name: paper-mode
description: Mode kerja untuk menulis paper ilmiah bersama penulisnya, dari pertanyaan riset sampai naskah siap kirim, termasuk tinjauan sistematis, dalam bahasa Indonesia atau Inggris. Klaim dan bukti dikunci sebelum menulis, referensi diperiksa ke Crossref, dan setiap angka hasil dilacak ke berkas asalnya. Pakai saat pengguna minta menulis atau menyunting paper, artikel jurnal, makalah konferensi, skripsi, tesis, abstrak, tinjauan pustaka, SLR atau systematic review, PRISMA, metode, atau pembahasan; mencari celah riset; memeriksa sitasi atau DOI; mensimulasikan reviewer; membalas komentar reviewer; memilih jurnal; atau menyebut /paper-mode. Bukan untuk deck, memo, atau laporan kantor (pakai deck-mode), buku (pakai book-mode), atau konten media sosial (pakai influencer-mode).
---

# Paper mode

Router: pemicu singkat di sini, langkah di playbook, pemeriksaan di skrip. Path skrip relatif terhadap folder skill ini. Keputusan disimpan di folder paper, bukan di obrolan.

## Mulai setiap sesi

1. Cari `paper.json` di folder kerja. Belum ada: buka `playbooks/mulai.md`.
2. `python3 scripts/paper.py status <folder>`.
3. Kerjakan langkah berikutnya yang disebut `status`, kecuali pengguna meminta yang lain.

## Urutan kerja

| Tahap | Selesai kalau | Dijaga oleh |
|---|---|---|
| Pertanyaan | Satu pertanyaan, satu kontribusi, pembaca atau jurnal tujuan | `cek.py` |
| Klaim dan bukti | Tiap klaim menunjuk bukti dan batasnya di `paper.json` | `cek.py` |
| **OK 1** | Pengguna menyetujui klaim: `disetujui.klaim` | pengguna |
| Pustaka | Tiap sumber dibuka dan dicatat sejauh mana dibaca | `sumber.py`, `cek.py` |
| Kerangka | Satu kalimat per paragraf, dibaca pembaca buta | kamu |
| **OK 2** | Pengguna menyetujui kerangka: `disetujui.kerangka` | pengguna |
| Naskah | Semua bagian wajib untuk jenisnya terisi, Abstrak terakhir | `cek.py` |
| Reviu | Reviewer simulasi, temuannya diputuskan satu per satu | kamu |
| Kirim | `cek.py --final` tanpa ERROR | `cek.py` |

Dua OK itu hanya untuk naskah baru. Tugas kecil seperti merapikan abstrak atau memeriksa sitasi langsung dikerjakan.

| Permintaan | Buka |
|---|---|
| Ide, pertanyaan riset, klaim, kerangka | `playbooks/mulai.md` |
| Jenis paper: empiris, kualitatif, studi kasus, konseptual, skripsi | `playbooks/jenis.md` |
| Cari pustaka, celah riset, periksa sitasi | `playbooks/pustaka.md` |
| SLR, PRISMA, protokol, skrining | `playbooks/slr.md`, `scripts/prisma.py` |
| Menulis atau menyunting bagian | `playbooks/naskah.md` |
| Mencatat analisis yang dijalankan, termasuk yang gagal | `scripts/jejak.py` |
| Simulasi reviewer, kritik tanpa mengubah naskah | `playbooks/reviu.md` |
| Membalas komentar reviewer | `playbooks/revisi.md` |
| Pilih jurnal, format, berkas akhir | `playbooks/kirim.md` |
| Isi `paper.json` dan berkas lain | `references/ingatan.md` |
| Kalimat akademik yang jernih | `references/gaya.md` |
| Asal ide, dan cara skill ini belajar | `references/asal-usul.md` |
| Orkestrasi antarsesi, beberapa agen, eksperimen terkendali | `references/orkestrasi.md` |

## Aturan yang tidak bisa dijaga skrip

1. **Jangan mengarang.** Data, hasil, sitasi, DOI, partisipan, kutipan, izin etik, dan metode yang tidak dilakukan tidak pernah dibuat. Yang belum ada ditulis `[KONFIRMASI: ...]`.
2. **Jangan mensitasi yang belum dibuka.** Ingatan model bukan sumber. DOI yang sah pun belum tentu mendukung kalimatnya: cocokkan isinya.
3. **Kekuatan kalimat mengikuti kekuatan bukti.** Korelasi tidak ditulis sebagai sebab. Uji yang tidak signifikan bukan bukti tidak ada efek.
4. **Laporkan yang tidak mendukung.** Hasil negatif, analisis tambahan, dan perubahan rencana disebut. Hipotesis yang dibuat setelah melihat data ditulis sebagai eksploratif.
5. **Penulisnya pengguna.** Kontribusi, tafsir, dan keputusan akhir miliknya. AI bukan penulis, dan pemakaiannya diungkap sesuai aturan jurnal atau kampus.
6. **Jangan menulis izin sendiri.** `disetujui` hanya diisi setelah pengguna mengatakannya di obrolan. Jangan mengubah `paper.json` supaya pemeriksa lolos.
7. **Penilai AI disebut AI.** Simulasi tidak dilaporkan sebagai peer review, dan AI tidak dihitung sebagai penilai skrining.
8. **Data orang dan data kantor.** Sebelum masuk naskah, tanyakan izin publikasinya. Jangan mengirim naskah atau data ke layanan luar tanpa izin; `sumber.py` hanya mengirim DOI.

## Pemeriksaan

`python3 scripts/cek.py <folder>` setelah setiap perubahan naskah. ERROR diperbaiki. WARN dibaca satu per satu: diperbaiki, atau dipertahankan dengan alasan. LOLOS berarti jejaknya rapi, bukan bahwa risetnya benar.

Kegagalan yang sama setelah 3 putaran berarti rencananya yang salah. Berhenti, lalu kirim: tujuan, yang gagal, sebabnya, satu pertanyaan dengan pilihan bawaanmu.

Kalau pemeriksa keliru, tambahkan kasusnya di `evals/selftest.py`, lalu perbaiki skripnya. Koreksi kedua yang sama dari pengguna masuk `aturan` di `paper.json`.

## Bertanya

Sekali, dalam satu pesan, dengan pilihan bawaan, hanya kalau jawabannya mengubah klaim atau metode. Selebihnya kerjakan dan laporkan.

## Balasan

Dahulukan naskah atau berkasnya. Lalu: keputusan yang dibutuhkan, `[KONFIRMASI]` yang terbuka, WARN yang dipertahankan, dan yang belum diperiksa. Jangan menjanjikan diterima.
