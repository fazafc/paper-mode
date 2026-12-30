# Naskah

Satu berkas per bagian di `bagian/`, Markdown, sitasi `[@kunci]`. Urutan menulis untuk riset berdata: Metode, Hasil, Pembahasan, Pendahuluan, Abstrak, Judul. Konseptual: Argumen, Landasan, Implikasi, Pendahuluan, Abstrak. Tuntutan khusus tiap jenis ada di `jenis.md`.

| Bagian | Tugasnya | Jebakan |
|---|---|---|
| Judul | Temuan atau pertanyaan, bisa ditemukan lewat pencarian | Menjanjikan lebih dari datanya |
| Abstrak | Masalah, celah, cara, hasil dengan angka, arti | Angka yang tidak ada di isi |
| Pendahuluan | Dari masalah ke celah ke pertanyaan ke kontribusi | Sejarah topik yang panjang |
| Metode | Orang lain bisa mengulanginya | Langkah yang tidak dilakukan; perubahan rencana disembunyikan |
| Hasil | Yang ditemukan, sesuai urutan klaim | Tafsir; hanya nilai p tanpa ukuran efek |
| Pembahasan | Jawaban, penjelasan lain, keterbatasan, implikasi | Mengulang Hasil; klaim baru |

1. Tulis dari kerangka yang disetujui. Satu paragraf, satu gagasan, kalimat pertamanya membawa gagasan itu.
2. Tiap angka hasil penelitian sendiri didaftarkan di `angka.json` dengan berkas asalnya. Salin dari berkas, jangan dari obrolan. Bisa dihitung ulang: hitung ulang.
3. Sebelum menulis perbandingan, pastikan kedua sisi memakai satuan, periode, dan populasi yang sama.
4. Laporkan ukuran efek, ketidakpastian, dan jumlah sampel. Sebutkan jumlah uji yang dijalankan, bukan hanya yang berhasil.
   Tiap uji yang dijalankan masuk `scripts/jejak.py catat`, termasuk yang hasilnya tidak mendukung. Rencananya dicatat sebelum hasilnya dilihat. Setelah ditulis di naskah: `jejak.py lapor`. `cek.py --final` menolak analisis yang tercatat tetapi tidak dilaporkan.
5. Baca `references/gaya.md`, lalu `python3 scripts/cek.py <folder>`.
6. Menyunting: perubahan sekecil mungkin. Angka, sitasi, istilah, dan makna tidak berubah tanpa disebut.

**Balasan:** berkasnya, yang berubah, `[KONFIRMASI]` yang terbuka.
