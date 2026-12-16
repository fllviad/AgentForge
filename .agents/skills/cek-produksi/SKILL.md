---
name: cek-produksi
description: 'Ubah sinyal produksi yang diekspor User (log error, crash, keluhan, kinerja di logs/produksi/) menjadi usulan task dan pelajaran. Dipakai mingguan saat Mode Maintenance (modul siklus-hidup-proyek 50 D2) atau saat User meminta. Baca-saja terhadap kode; tidak mengakses produksi langsung.'
---
<!-- DIBUAT OTOMATIS dari `.claude/skills/cek-produksi/SKILL.md` oleh `tools/sinkron_adapter.py`. Jangan diedit di sini;
     edit sumbernya lalu jalankan `python tools/sinkron_adapter.py`. -->

Catatan Antigravity: subagen dipanggil lewat `invoke_subagent` dengan nama di `.agents/agents/`; pagar ada di `.agents/hooks.json` (modul `platform-antigravity.md` bagian 51).

Baca modul `.agents/rules/siklus-hidup-proyek.md` bagian 50 D2 dan bagian berjudul "Sinyal Produksi" di
`OPERATIONS.md` lebih dulu. Cari judulnya tanpa peka huruf dan tanpa menebak letak berkas:
`git grep -n -i "sinyal produksi" -- "*OPERATIONS.md"` (berkas bisa di root atau `docs/`; nomor bagian dan
huruf besar-kecil judul bisa berbeda di proyek lama). Tidak ketemu: cari juga berkas yang belum dikomit dengan
`rg -n -i "sinyal produksi" -g OPERATIONS.md` (rg menghormati .gitignore, jadi tidak membaca `.env`).

1. Sumber: folder `(teks yang User tulis setelah /cek-produksi; kosong bila tidak ada)` atau `logs/produksi/`. Tidak ada berkas = BERHENTI dan minta User mengekspor
   sinyal sesuai bagian "Sinyal Produksi" di `OPERATIONS.md`. Jangan login atau memanggil server/dashboard produksi.
2. Data pribadi pengguna (nama, email, nomor, alamat) tidak disalin ke laporan atau task; sebut sebagai
   "pengguna A/B". Nilai rahasia yang terlihat di log: BERHENTI, lapor ke User untuk dirotasi (19C).
3. Kelompokkan sinyal per pola (pesan galat yang sama, layar/endpoint yang sama, versi aplikasi). Untuk tiap pola:
   jumlah kejadian, rentang waktu, versi terdampak, perkiraan dampak ke pengguna, dan dugaan area kode
   (tandai sebagai DUGAAN sampai dibuktikan; cari pemanggil dengan subagen `pencari`).
4. Cocokkan dengan `docs/TASKS.md` (sudah ada task?) dan cari label area di
   `docs/LESSONS.md docs/standards/PITFALLS.md` (sudah pernah terjadi?).
5. Laporkan dalam SATU blok kode (baris pertama `UNTUK USER`): tabel pola -> dampak -> usulan task (judul,
   prioritas, kriteria selesai) -> rujukan LESSONS/PITFALLS. Task baru ditulis ke `docs/TASKS.md` HANYA setelah
   User setuju. Simpan ringkasan di `logs/produksi/ringkasan_<tanggal>.md`.
