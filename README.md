# paper-mode

Skill Claude Code untuk menulis paper ilmiah bersama penulisnya, dari pertanyaan riset sampai naskah siap kirim. Bahasa Indonesia atau Inggris.

Status: **baseline**. Skripnya diuji dengan paper contoh buatan, belum dengan paper sungguhan.

- **Klaim dulu, kalimat belakangan.** Tiap klaim menunjuk bukti dan batasnya, dan disetujui penulis sebelum naskah ditulis.
- **Enam jenis paper.** Empiris, kualitatif, studi kasus, konseptual, SLR, dan skripsi/tesis, masing-masing dengan susunan dan pemeriksaannya.
- **Kutipan partisipan dicocokkan** dengan transkripnya, supaya tidak ada yang dikarang.
- **Referensi diperiksa.** Metadata diambil dari Crossref lewat DOI. DOI yang tidak ada, judul yang tidak cocok, dan artikel yang ditarik ditandai.
- **Tidak mensitasi yang belum dibaca.** Tiap sumber dicatat: penuh, abstrak, atau belum.
- **Angka punya asal.** Angka di Hasil dan Abstrak harus terdaftar bersama berkas datanya.
- **SLR yang bisa diulang.** Angka PRISMA dihitung dari log skrining dua penilai, tidak diketik. AI tidak dihitung sebagai penilai.
- **Reviewer simulasi dan balasan reviewer.** Setiap temuan wajib mengutip naskah.

## Pasang

```bash
git clone https://github.com/fazafc/paper-mode.git
```

```bash
cp -R paper-mode/skills/paper-mode ~/.claude/skills/
```

Butuh Python 3. `pandoc` hanya untuk membuat Word. Di Claude Code, ketik `/paper-mode` atau bilang "aku mau menulis paper".

## Skrip

| Perintah | Guna |
|---|---|
| `paper.py mulai / jenis / status / rakit <folder>` | Membuat folder paper, memilih jenisnya, melihat langkah berikutnya, membuat Word |
| `sumber.py tambah <folder> <kunci> <doi>` | Menambah referensi dari Crossref |
| `sumber.py cek <folder>` | Memeriksa semua DOI |
| `jejak.py catat / lapor / cek <folder>` | Mencatat semua analisis, dan menandai yang tidak dilaporkan |
| `prisma.py mulai / cek <folder>` | Log SLR dan hitungan alur PRISMA |
| `cek.py <folder> [--final]` | Memeriksa sitasi, angka, klaim, dan kelengkapan |

## Uji

```bash
python3 skills/paper-mode/evals/selftest.py
```

LOLOS berarti jejak buktinya rapi. Kebenaran klaim, ketepatan statistik, dan kecocokan isi sumber tetap diperiksa manusia.

## Kredit

Kerangkanya diadaptasi dari [poteto-mode](https://github.com/cursor/plugins/blob/main/pstack/skills/poteto-mode/SKILL.md) karya Lauren Tan (@poteto), MIT, lewat [deck-mode](https://github.com/fazafc/deck-mode-skill) dan influencer-mode. Rinciannya di `skills/paper-mode/references/asal-usul.md`. Lisensi: MIT.
