---
name: cek-siap-rilis
description: 'Periksa apakah aplikasi siap dirilis dengan membaca daftar cek yang sudah ada (Hardening, Playbook, modul) dan mencocokkannya dengan bukti di repo. Dipakai di Sprint Hardening dan sebelum Go Live. Tidak mengubah proyek (hanya menulis satu laporan di logs/); hasilnya putusan, status tiap butir, dan tiga perbaikan pertama untuk User.'
---
<!-- DIBUAT OTOMATIS dari `.claude/skills/cek-siap-rilis/SKILL.md` oleh `tools/sinkron_adapter.py`. Jangan diedit di sini;
     edit sumbernya lalu jalankan `python tools/sinkron_adapter.py`. -->

Catatan Antigravity: subagen dipanggil lewat `invoke_subagent` dengan nama di `.agents/agents/`; pagar ada di `.agents/hooks.json` (modul `platform-antigravity.md` bagian 51).

Skill ini BACA-SAJA: tidak memperbaiki apa pun; satu-satunya berkas yang ditulis adalah rincian laporan di `logs/`.
Hasilnya usulan task.

Lingkup: (teks yang User tulis setelah /cek-siap-rilis; kosong bila tidak ada) (kosong = semua daftar di bawah)

1. **Baca daftar yang ada, jangan menyalin isinya ke laporan:** `docs/TASKS.md` fase Hardening, syarat UAT di modul
   `sprint-dan-siklus-task.md` (43B), Playbook D.7.3 (web), D.7.7 (waktu muat), I.7 (keamanan), R.3 (web publik), V.2 (data pribadi), modul `fitur-ai-dalam-produk.md` bila produk memanggil model AI,
   dan Playbook R.4 bila `Tujuan produk:` di `docs/PROJECT.md` memuat Komersial.

2. **Beri status tiap butir:**
   - ADA: tulis buktinya (jalur berkas atau keluaran perintah).
   - BELUM.
   - TIDAK BISA DICEK: hanya bisa dipastikan User (mis. pengaturan DNS, akun toko); tulis cara memastikannya.
   - TIDAK BERLAKU: <alasan>.
   Dugaan atau nama berkas saja bukan bukti. Berkas rahasia tidak dibaca (`AGENTS.md` 19C); perintah yang menyentuh
   server atau produksi tidak dijalankan (bagian 11).

3. **Laporan.** Tulis status dan bukti tiap butir ke `logs/cek_siap_rilis_<tanggal>.md`, lalu beri ringkasannya
   sebagai teks biasa, tanpa emoji, dengan bagian:
   ```
   PUTUSAN: <satu kalimat: siap | belum siap karena ... | siap dengan risiko ...>
   RISIKO TERBESAR (urut: uang, data hilang, rahasia bocor, lalu lainnya):
   BELUM:
   TIDAK BISA DICEK (User memastikan):
   ADA / TIDAK BERLAKU: <jumlah per daftar; rincian di logs/cek_siap_rilis_<tanggal>.md>
   TIGA PERBAIKAN PERTAMA:
   ```

4. Usulan task baru ditulis ke `docs/TASKS.md` oleh Main Agent sesudah laporan, bukan oleh skill ini.
