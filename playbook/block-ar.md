<!-- Pecahan playbook. Master utuh disimpan User di luar kit; jangan diedit di sini, buat ulang lewat tools/pecah_playbook.py --sumber <master>. -->

# BLOCK AR — DESAIN KODE UNTUK SEMUA STACK (BARU, AgentForge 1.3.0)

Berlaku untuk bahasa dan kerangka apa pun. Pilihan konkret proyek (struktur lapisan, pola galat, pola validasi, contoh dari kode proyek sendiri) dicatat di `docs/CODE.md`; panduan per bahasa atau per proyek boleh menambah, tidak boleh melonggarkan blok ini. Prinsip dasar ada di A.2 (termasuk SOLID secara pragmatis) dan aturan 9-10 (jangan over-engineering, lingkup perubahan).

## AR.1 Cari dan pakai yang sudah ada
- Sebelum membuat fungsi, util, komponen, atau query baru: cari yang serupa di repo dan pakai ulang. Ikuti pola modul tetangga. Pola baru yang menggantikan pola lama butuh ADR (C.6); dilarang ada dua pola untuk hal yang sama tanpa rencana migrasi.
- Kesalahan khas kode buatan agent adalah duplikasi dan pergeseran arsitektur: setiap sesi menulis ulang solusi yang sudah ada.

## AR.2 Lapisan dan batas
- Batas masuk (route, perintah, handler UI) tipis: terima, validasi, panggil logika domain, kembalikan hasil. Logika domain tidak bergantung pada kerangka UI atau HTTP. Akses data terkumpul di tempat yang jelas.
- Di frontend, satu modul menjadi satu-satunya pemanggil backend (mis. satu berkas service); komponen tidak memanggil backend langsung.
- Berkas yang di `docs/CODE.md` bagian 2 ditandai "terlalu besar" tidak ditambah logika baru; logika baru masuk modul terpisah. Memecah berkas lama = task tersendiri, bukan sambilan.
- Ekspor util wajib punya pemakai di kode produksi. Util yang hidup hanya karena tesnya: sebutkan sebagai kode mati dan usulkan penghapusannya bersama tesnya lewat prosedur AGENTS.md 10 dan 18 (tabel bukti; ACC bila ragu); jangan dihapus diam-diam.

## AR.3 Penanganan galat
- Dilarang menelan kegagalan: tidak ada `catch` kosong, tidak ada `catch` yang hanya mencatat ke konsol, dan lapisan akses data tidak mengubah KEGAGALAN (database/jaringan gagal) menjadi nilai kosong (daftar kosong, `null`, nol). Hasil "tidak ditemukan" atau "kosong" yang SAH tetap dikembalikan sebagai nilai kosong; yang dilarang adalah menyamarkan kegagalan sebagai hasil sah. Contoh nyata: belasan fungsi layanan mengubah galat database menjadi daftar kosong sehingga layar tampak "tidak ada data" saat database gagal.
- Setiap galat punya jalur yang terlihat pengguna (pesan yang bisa dipahami) dan jejak untuk debugging (log dengan konteks).
- Satu penyensor pusat membersihkan rahasia (kunci API, token di URL, badan respons hulu) sebelum teks galat masuk log, database, atau chat (AGENTS.md 19C); daftar nama variabel rahasianya dikunci tes. Pesan SDK pihak ketiga dan URL bertoken dianggap berisi rahasia.
- Satu pola galat per proyek (tipe galat domain, cara mengubahnya di batas), ditulis di `docs/CODE.md`.

## AR.4 Validasi
- Validasi di batas masuk; validasi yang BERWENANG ada di server/backend. Frontend boleh meniru untuk umpan balik cepat, tetapi aturan sumbernya satu; bila ada dua lapis, tes memastikan keduanya sama.

## AR.5 Konstanta dan rujukan
- Angka bisnis (batas, plafon, durasi, tarif) menjadi konstanta bernama di satu tempat. Dokumen merujuk NAMA konstanta atau fungsi, bukan nomor baris yang akan bergeser.

## AR.6 Waktu di kode
- Tanggal lokal dibuat lewat helper proyek, bukan dari representasi UTC (mis. `toISOString()` menggeser tanggal sehari di zona UTC+7). Penyuntikan "sekarang": AQ.3.

## AR.7 Desain tes
- Tes mengimpor kode PRODUKSI; dilarang menyalin logika ke dalam tes. Contoh nyata: enam berkas tes menguji salinan logika dan tetap lulus walau kode produksinya salah.
- Tiruan (mock/fake) backend memeriksa ATURAN yang sama dengan aslinya, atau dibuat dari kontrak yang sama; tes kontrak mengunci minimal satu aturan per perintah, bukan hanya nama perintah. Contoh nyata: tiruan menerima pilihan yang selalu ditolak backend asli, sehingga cacat tidak terlihat di tes e2e selama berbulan-bulan.
- Keluaran yang memuat waktu sekarang dinormalkan sebelum dibandingkan. Logika per hari diuji dengan zona waktu sesi yang berbeda (mis. UTC dan zona lain).
- Pengunci tersembunyi (jumlah panggilan, snapshot, teks): standar-rekayasa 23B butir 7.
- Fitur yang menyentuh uang atau invarian menambah tes invarian (AQ.4); operasi multi-langkah punya tes semua-atau-tidak; kuota, batas percobaan, dan penomoran punya tes pemanggilan bersamaan.
- Rincian piramida tes dan data terisolasi: O.

## AR.8 Metode debugging
Langkah dasar (reproduksi, bukti dari error nyata, satu hipotesis pada satu waktu, perbaikan terkecil, verifikasi ulang) ada di aturan inti bagian 25. Tambahan di sini:
- Persempit dengan cara terstruktur (bisect riwayat git, matikan bagian, perkecil masukan), bukan mengubah banyak hal sekaligus.
- Perbaiki akar masalah, bukan gejala; setelah ketemu, cari tempat lain dengan pola yang sama.
- Tes regresi yang merah sebelum perbaikan dan hijau sesudahnya (23B butir 6).
- Bila masalahnya berarti (bug yang lolos ke data asli atau pengguna, insiden, review TIDAK LULUS, kesalahan berulang), tulis entri `docs/LESSONS.md`.
Dilarang: menambal gejala, mematikan atau melewati tes, dan menaikkan batas waktu tanpa bukti penyebabnya.

## AR.9 Checklist code review
Dipakai reviewer independen (modul delegasi-dan-subagen) dan sebelum merge. Urut keparahan; setiap temuan ditulis dengan skenario gagal yang konkret (masukan, keadaan, akibat).
1. Kebenaran dan kasus tepi: kosong, null, batas atas/bawah, zona waktu, periode terlewat atau sebagian.
2. Integritas data: invarian proyek, operasi multi-langkah dalam satu transaksi, penghapusan dan catatan otomatis (AQ.4-AQ.6).
3. Galat: ditelan, diubah jadi nilai kosong, atau membocorkan rahasia (AR.3).
4. Keamanan: baseline per task (standar-rekayasa 46B), otorisasi dan batas hak lewat satu sumber (AQ.8), injeksi, mass assignment, RCE, storage publik: butir checklist I.7 yang relevan dengan perubahan.
5. Duplikasi dan pola menyimpang dari modul tetangga (AR.1).
6. Tes membuktikan perilaku: merah sebelum perbaikan, mengimpor kode asli, tiruan sesuai aturan (AR.7).
7. Migrasi aman (AQ.9) bila skema berubah.
8. Perubahan di luar lingkup task (aturan 10).
9. Dokumen terkait diperbarui: `docs/DATABASE.md`, `docs/CODE.md`, `docs/LESSONS.md`, ADR.

## AR.10 Keterbacaan (praktik umum)
- Satu fungsi satu tugas; nama menyatakan efek (lihat AQ.7); komentar menjelaskan ALASAN, bukan mengulang kode.

---

