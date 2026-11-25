<!-- Pecahan playbook. Master utuh disimpan User di luar kit; jangan diedit di sini, buat ulang lewat tools/pecah_playbook.py --sumber <master>. -->

# BLOCK AA — INTERNATIONALIZATION (UTF-8, UTC ISO-8601) & LOCALIZATION

## AA.1 Internationalization (i18n)
Gunakan encoding **UTF-8** secara universal. Pisahkan string UI dari logika aplikasi. Seluruh timestamp di database dan API internal WAJIB disimpan dalam format **UTC ISO-8601** (`YYYY-MM-DDTHH:mm:ssZ`). Konversi ke zona waktu lokal pengguna dilakukan hanya di lapisan presentasi client.

*Pengecualian penting (ver.claude):* "simpan UTC" berlaku untuk **kejadian yang sudah terjadi** (waktu transaksi, absen masuk, log). Untuk **jadwal masa depan berbasis jam dinding lokal** (shift kerja jam 08.00 WIB, janji temu, jam buka toko, cut-off payroll) simpan **tanggal-waktu lokal + ID zona IANA** (mis. `Asia/Jakarta`, `Asia/Makassar`, `Asia/Jayapura`), lalu hitung UTC saat dibutuhkan. Indonesia punya tiga zona waktu; jangan mengasumsikan semua cabang di WIB. Tanggal tanpa jam (tanggal lahir, tanggal gajian) disimpan sebagai tipe `DATE`, bukan timestamp tengah malam UTC yang bisa bergeser satu hari. Rincian lain di Block AN.

---

