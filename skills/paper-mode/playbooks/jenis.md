# Jenis paper

Tentukan dari pertanyaannya, bukan dari kebiasaan. Kalau ragu antara dua, tanyakan ke pengguna dengan pilihan bawaanmu.

| Pertanyaannya | Jenis |
|---|---|
| Seberapa besar, apakah berhubungan, apakah berpengaruh | `empiris` |
| Bagaimana orang mengalami atau memaknai sesuatu | `kualitatif` |
| Bagaimana dan mengapa ini terjadi di tempat ini | `studi-kasus` |
| Bagaimana sebuah konsep sebaiknya dipahami atau dihubungkan | `konseptual` |
| Apa yang sudah diketahui dari studi yang ada | `slr`, lanjut ke `slr.md` |
| Salah satu di atas, untuk syarat lulus | `skripsi` (juga tesis dan disertasi) |

`python3 scripts/paper.py mulai <folder> <jenis>`. Mengganti di tengah jalan: `paper.py jenis <folder> <jenis>`; daftar bagian yang sudah kamu ubah sendiri tidak ditimpa. Panduan jurnal atau kampus selalu mengalahkan susunan bawaan.

## Empiris

- **Sebelum data dilihat:** hipotesis, variabel, uji, dan ukuran sampel beserta alasannya. Yang dibuat sesudahnya ditulis eksploratif.
- **Metode memuat:** populasi, cara memilih sampel, tingkat respons, instrumen dan keandalannya, data hilang, uji asumsi.
- **Hasil memuat:** ukuran efek, ketidakpastian, jumlah sampel, juga untuk yang tidak signifikan.
- **Reviewer akan bertanya:** adakah penyebab lain yang tidak diukur? Survei sekali waktu tidak bisa menjawab sebab-akibat.

## Kualitatif

- **Metode memuat:** tradisi yang dipakai (misalnya tematik, fenomenologi, grounded theory), alasan memilih partisipan, kapan pengumpulan dihentikan, cara pengodean, posisi peneliti terhadap partisipan.
- **Temuan** disusun menurut tema, bukan menurut pertanyaan wawancara. Tema adalah pernyataan ("Pemilik menunda karena takut salah"), bukan topik ("Hambatan").
- **Kutipan partisipan** ditulis sebagai blok `> "..." (P3)`. Transkrip anonim disimpan di `data/transkrip/` sebagai `.txt` atau `.md`; `cek.py` menolak kutipan yang tidak ada di sana. Potongan ditandai `[...]`. Kalau kutipannya diterjemahkan, simpan terjemahan yang sudah diperiksa penulis di folder yang sama.
- Tampilkan kasus yang tidak cocok dengan temanya. Jangan memakai persen untuk sampel kecil.
- **Reviewer akan bertanya:** bagaimana dari transkrip sampai ke tema? Sediakan contoh jejak kode.

## Studi kasus

- **Batas kasus:** apa, di mana, kapan mulai dan berakhir, dan mengapa kasus ini. "Karena mudah diakses" ditulis apa adanya.
- **Bukti** dari minimal dua jenis sumber, misalnya wawancara dan dokumen. Kutipan mengikuti aturan kualitatif.
- **Kasus** diceritakan dulu secara kronologis, baru dianalisis di Temuan. Fakta dan tafsir dipisah.
- Tiap klaim punya `tandingan`: penjelasan lain, dan bukti yang membuatnya kalah.
- Generalisasi ke teori, bukan ke populasi.
- **Kasus di tempat kerja sendiri:** sebutkan posisimu, dan minta izin organisasi sebelum namanya, angkanya, atau dokumennya masuk naskah.

## Konseptual

- Tidak ada data baru, jadi tidak ada Metode dan Hasil. Yang dinilai adalah ketajaman argumen.
- **Landasan** menunjukkan ketegangan antara gagasan yang ada, bukan daftar definisi. Sebutkan cara memilih literaturnya.
- **Argumen** disusun sebagai proposisi: pernyataan, alasan, dan kondisi berlakunya. Tiap proposisi harus bisa diuji orang lain.
- Tiap klaim punya `tandingan`: bantahan terkuat dan jawabannya.
- **Reviewer akan bertanya:** apa yang bisa dilihat sekarang yang sebelumnya tidak? Gambar kotak dan panah bukan teori kalau panahnya tidak dijelaskan.

## Skripsi, tesis, disertasi

- Minta pedoman kampus lebih dulu: susunan bab, batas kata, gaya sitasi, aturan pemakaian AI. Isikan ke `paper.json`.
- Pakai juga bagian jenis risetnya di atas. Susunan bawaan ini untuk riset lapangan.
- **Keputusan pembimbing** dicatat bertanggal di `bimbingan.md`: yang diminta, yang diubah, yang belum. Kalau bertentangan dengan masukan lama, tanyakan, jangan memilih diam-diam.
- Satu benang: tiap rumusan masalah punya jawabannya di Hasil dan di Kesimpulan, dengan urutan yang sama.
- Tulisan ini diuji lisan. Mahasiswa harus bisa menjelaskan tiap metode dan angka tanpa bantuan. Tawarkan simulasi sidang: satu pertanyaan sekali jalan, dari yang paling lemah.
- Kalau kampus melarang teks buatan AI, batasi diri pada pertanyaan, kritik, dan pemeriksaan.
