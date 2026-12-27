# CODE.md (Desain Kode Proyek)

Dokumen ini mencatat PILIHAN KONKRET cara menulis kode di proyek ini: lapisan, pola galat, validasi, dan contoh dari kode proyek sendiri. Aturan umumnya ada di playbook Block AR (berlaku untuk semua stack); dokumen ini boleh menambah aturan, tidak boleh melonggarkan Block AR. Lokasi di proyek: `docs/CODE.md`.

Cara mengisi: tulis yang BENAR-BENAR dipakai, dengan rujukan berkas nyata sebagai contoh "begini di proyek ini". Hindari kalimat umum ("tulis kode bersih"); tulis keputusan yang mengubah perilaku agent ("galat domain dilempar sebagai DomainError(kode, pesan); di batas HTTP diubah menjadi status 4xx dengan pesan untuk pengguna"). Agent membaca bagian yang relevan sebelum menulis kode, dan memperbaruinya bila task mengubah pola. Rujuk nama fungsi, tes, konstanta, atau berkas, bukan nomor baris (nomor baris cepat bergeser; AR.5).

---

## 1. Stack dan perangkat
- Bahasa dan kerangka: `[...]`
- Format dan lint: `[alat + perintah]` (gaya penamaan dan format diserahkan ke alat ini)
- Perintah tes: `[...]`

## 2. Struktur folder dan lapisan
Satu-satunya tempat susunan folder kode ditulis; dokumen lain menautkan ke sini. Proyek baru memilih satu pohon dari `templates/STRUKTUR_FOLDER.md` di folder kit acuan; proyek berjalan mencatat susunan yang nyata.

```
[pohon folder kode, satu baris per folder]
```

| Lapisan | Lokasi | Tanggung jawab | Contoh berkas |
|---|---|---|---|
| Batas masuk (route/command/UI) | `[...]` | Terima, validasi, panggil domain, kembalikan hasil | `[...]` |
| Logika domain | `[...]` | Aturan bisnis | `[...]` |
| Akses data | `[...]` | Query dan transaksi | `[...]` |
| Satu-satunya pemanggil backend (frontend) | `[...]` | | `[...]` |

Berkas yang ditandai "terlalu besar" (tidak ditambah logika baru; AR.2): `[daftar, atau "Tidak ada"]`.

## 3. Pola galat
- Tipe galat domain: `[...]`
- Perubahan galat di batas (mis. menjadi pesan untuk UI / status HTTP): `[...]`
- Penampilan ke pengguna: `[mis. toast / banner / pesan di form]`
- Penyensor rahasia pusat: `[nama fungsi dan berkas]` (AR.3)
- Contoh benar dari kode proyek: `[berkas:fungsi]`

## 4. Validasi
- Validasi berwenang: `[lokasi]`; peniruan di frontend: `[lokasi]` (AR.4)
- Contoh: `[berkas:fungsi]`

## 5. Konstanta, konfigurasi, dan waktu
- Lokasi konstanta bisnis: `[berkas]`
- Helper tanggal/zona waktu: `[berkas:fungsi]` (AR.6)
- Cara "sekarang" disuntikkan: `[...]`

## 6. Pola tes
- Letak dan penamaan tes: `[...]`
- Tiruan backend dan tes kontraknya: `[berkas]` (AR.7)
- Tes invarian, konkurensi, dan semua-atau-tidak yang sudah ada: `[...]`
- Data tes: `[pintu menjalankan tes, database tes]` (AQ.10)

## 7. Pola yang sengaja dihindari
Pola yang pernah dipakai lalu ditinggalkan (agar agent tidak menghidupkannya lagi), dengan rujukan ADR atau entri `docs/LESSONS.md`:
- `[...]`
