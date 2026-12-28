# Kirim

1. **Pilih jurnal.** Bandingkan 3 calon dari situs resminya: cakupan, jenis artikel, batas kata, biaya, lama reviu, akses terbuka, indeksasi. Catat tanggal melihatnya. Peringkat (SINTA, Scopus) diperiksa di situs resminya, tidak dari ingatan. Waspadai jurnal predator: reviu kilat, biaya tersembunyi, dewan redaksi yang tidak bisa dicek.
2. Isi `batas_kata`, `batas_abstrak`, `bagian_wajib`, dan `pernyataan_wajib` dari panduan penulis. Unduh gaya sitasi CSL-nya sebagai `gaya.csl` atas izin pengguna.
3. **Pernyataan:** kontribusi penulis, pendanaan, konflik kepentingan, izin etik, ketersediaan data, pemakaian AI. Isinya dari pengguna. Yang belum diketahui: `[KONFIRMASI]`.
4. `python3 scripts/sumber.py cek <folder>`, lalu `python3 scripts/cek.py <folder> --final`.
5. `python3 scripts/paper.py rakit <folder>` menghasilkan `hasil/paper.docx`. Buka dan lihat tiap halamannya: tabel, gambar, daftar pustaka.
6. Pengguna yang mengirim. Jangan membuat akun, mengunggah, atau menyetujui perjanjian hak cipta.
