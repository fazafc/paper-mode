# Ingatan paper

```
<folder>/
  paper.json      keputusan, klaim, persetujuan, aturan
  sumber.json     metadata pustaka, format CSL-JSON
  bacaan.json     sejauh mana tiap sumber dibaca dan temuannya
  angka.json      asal tiap angka hasil penelitian sendiri
  jejak.tsv       semua analisis yang dijalankan, hanya ditambah lewat jejak.py
  pustaka.md      catatan pencarian
  pencarian.csv   khusus SLR: log pencarian per basis data
  skrining.csv    khusus SLR: keputusan dua penilai, asal angka PRISMA
  bagian/*.md     naskah, digabung menurut nama berkas
  data/           berkas asal angka
  data/transkrip/ transkrip anonim, asal kutipan partisipan
  bimbingan.md    khusus skripsi: keputusan pembimbing bertanggal
  hasil/          buatan skrip, jangan diedit
```

`paper.json`
```json
{
  "judul": "", "penulis": [], "bahasa": "id", "jenis": "empiris", "tujuan": "",
  "pertanyaan": "", "kontribusi": "",
  "klaim": [{"isi": "", "bukti": "", "batas": ""}],
  "disetujui": {"klaim": false, "kerangka": false},
  "batas_kata": 6000, "batas_abstrak": 250,
  "bagian_wajib": ["abstrak", "pendahuluan", "metode", "hasil", "pembahasan"],
  "pernyataan_wajib": ["konflik kepentingan", "ketersediaan data", "penggunaan AI"],
  "aturan": [{"pola": "\\bobyek\\b", "ganti": "Pakai objek."}]
}
```
`jenis`: lihat `playbooks/jenis.md`; menentukan isi bawaan `bagian_wajib`, `pernyataan_wajib`, dan `batas_kata`. `tandingan` pada klaim: penjelasan lain atau bantahan terkuat, untuk studi kasus dan konseptual. Pada `slr`, `cek.py --final` juga menjalankan `prisma.py`.

`bagian_wajib` dicocokkan dengan nama berkas (`03-metode.md`). `pernyataan_wajib` dicocokkan dengan teks naskah; untuk naskah Inggris, tulis versi Inggrisnya. Nama berkas boleh tetap Indonesia walau naskahnya Inggris.

`bacaan.json`
```json
{"lecun2015": {"dibaca": "penuh", "temuan": "", "lokasi": "hlm. 437", "batas": ""}}
```

`angka.json`: `nilai` ditulis persis seperti di naskah. `asal` relatif terhadap folder paper dan harus ada.
```json
[{"nilai": "12,4%", "asal": "data/hasil.csv", "cara": "selisih rerata dibagi rerata awal"}]
```
`cek.py` memastikan angka itu terdaftar dan berkasnya ada. Ia tidak menghitung ulang nilainya.
