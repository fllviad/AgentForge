---
name: peta-bisnis
description: 'Kumpulkan aturan bisnis yang benar-benar berjalan di aplikasi (uang, hak akses, batas paket, nasib data, angka yang dilihat pengguna), cocokkan dengan dokumen dan keputusan lama User, lalu tunjukkan yang bertentangan atau belum disahkan. Dipakai saat mengambil alih proyek, sebelum fitur besar, dan sebelum Go Live. Tidak mengubah proyek (hanya menulis satu laporan di logs/); hasilnya usulan isi docs/ATURAN_BISNIS.md dan pertanyaan untuk User.'
---
<!-- DIBUAT OTOMATIS dari `.claude/skills/peta-bisnis/SKILL.md` oleh `tools/sinkron_adapter.py`. Jangan diedit di sini;
     edit sumbernya lalu jalankan `python tools/sinkron_adapter.py`. -->

Catatan Antigravity: subagen dipanggil lewat `invoke_subagent` dengan nama di `.agents/agents/`; pagar ada di `.agents/hooks.json` (modul `platform-antigravity.md` bagian 51).

Uji coba sejak AgentForge 1.8.0: baru dicoba di satu proyek (Databeat, 29 Desember 2026). Yang salah atau tidak berguna ditulis di laporan untuk pemelihara kit.

Skill ini BACA-SAJA: tidak mengubah kode atau dokumen; satu-satunya berkas yang ditulis adalah laporan di `logs/`.
Peta entitas dan alur lengkap tidak dibuat; itu sudah ada di `ARCHITECTURE.md`, `docs/DATABASE.md`, dan `APP_FLOW.md`.

Lingkup: (teks yang User tulis setelah /peta-bisnis; kosong bila tidak ada) (kosong = seluruh aplikasi)

1. **Aturan yang dicari.** Hanya yang memengaruhi salah satu dari lima hal ini:
   - Uang: harga, tagihan, potongan, pembulatan, kapan dianggap lunas.
   - Hak akses: siapa boleh melihat atau mengubah apa, dan pengecualiannya.
   - Batas paket: kuota, masa coba, apa yang terjadi saat habis atau berhenti.
   - Nasib data: berapa lama disimpan, kapan dihapus, siapa yang bisa menghapus.
   - Angka yang dilihat pengguna: cara menghitung total, saldo, dan statistik di layar.

2. **Ambil dari yang berjalan.** Cari di kode, skema, konfigurasi (nama variabel saja, `AGENTS.md` 19C), dan teks di layar atau halaman
   publik. Tulis jalur berkas dan barisnya. Aplikasi tidak dijalankan dan data pelanggan tidak dibuka.

3. **Cari keputusan lama SEBELUM bertanya.** Untuk tiap aturan, cari di `docs/ATURAN_BISNIS.md` bila ada, `docs/PROJECT.md`,
   `docs/TASKS.md`, `docs/SPRINT_LOG.md`, `PRD.md`, ADR (`ARCHITECTURE.md` bagian 7), dokumen fitur lain, dan docstring. Cari dengan
   nilai atau istilahnya (mis. `14 hari`, `masa coba`), bukan hanya nama fungsinya. Sudah pernah diputuskan = tulis tanggal dan
   tempatnya, jangan ditanyakan lagi. Keputusan yang saling bertentangan: yang terbaru berlaku, yang lama disebut. Dokumen berbaris
   sangat panjang: tampilkan potongan di sekitar kata kunci (`grep -o`), supaya hasilnya tidak terpotong sebelum bagian yang dicari.

4. **Beri status.**
   - DISAHKAN: ada keputusan User yang tercatat (tanggal dan tempat).
   - DIPUTUSKAN, BELUM DIBANGUN: User sudah memutuskan, kode belum mengikuti. Tulis ID task-nya; belum ada task = usulkan satu.
   - SEMENTARA: ada catatan bahwa nilainya sementara atau menunggu ACC.
   - BELUM: hanya ada di kode.
   - BERTENTANGAN: kode, dokumen, layar, atau skema berbeda dan belum diputuskan. Tulis dua sisinya.
   "Tidak ditemukan" hanya boleh ditulis bersama kata kunci yang dicari dan dokumen yang dibaca. Nilai yang hanya ada di database tidak
   bisa dipastikan dari kode: tulis "nilai di database, menurut <dokumen, tanggal>".

5. **Laporan.** Tabel lengkap ke `logs/peta_bisnis_<tanggal>.md` dengan kolom `Aturan | Nilai atau konstanta | Status | Kode | Tes`. Lalu
   ringkasan sebagai teks biasa, tanpa emoji, bahasa sehari-hari, tanpa nama fungsi, dengan bagian:
   ```
   JUMLAH: <n> aturan; <n> disahkan, <n> diputuskan belum dibangun, <n> sementara, <n> belum, <n> bertentangan
   BERTENTANGAN (urut: uang, data hilang, hak akses, lainnya): <yang terjadi sekarang | yang tertulis | rekomendasi>
   PERTANYAAN (maks 7, masing-masing dengan rekomendasi jawaban; hanya yang belum pernah diputuskan):
   JANJI DI LAYAR YANG TIDAK SESUAI PERILAKU APLIKASI:
   ```

6. Sesudah User menjawab, Main Agent (bukan skill ini) mengisi `docs/ATURAN_BISNIS.md` (templat: `templates/ATURAN_BISNIS.md` di folder
   kit acuan) dan membuat task untuk yang bertentangan. Perubahan yang menyentuh uang, hak akses, atau penghapusan data mengikuti
   kelas risikonya (`AGENTS.md` 7).
