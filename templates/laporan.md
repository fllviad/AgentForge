# Templat laporan agent ke User (AGENTS.md 8B)

Dipakai untuk setiap laporan akhir task atau sesi. Laporan adalah teks biasa, bukan blok kode; blok kode hanya untuk
teks yang akan disalin User. Gaya: `AGENTS.md` bagian 40.

Urutan:
1. **Hasil:** satu sampai lima baris. Baris pertama = yang paling penting untuk User.
2. **Bukti:** angka uji (mis. "577/577 lulus"), tautan commit, compare, PR, atau berkas laporan. Yang belum diuji
   disebut.
3. **Yang diputuskan atau dipasang sendiri**, hanya bila ada. Tampilan baru: sebut skill UI yang dipakai atau alasan
   tidak dipakai. Kalimat usang yang belum dibetulkan: sebut tasknya.
4. **Belum selesai**, hanya bila ada, beserta alasannya.
5. **Penutup:** satu langkah untuk User, atau "tidak ada".

Bila butuh ACC (daftar `AGENTS.md` bagian 11), penutupnya satu pertanyaan ya/tidak di paragraf sendiri yang menyebut
tindakan dan sasarannya dengan kata biasa. Sebelum pertanyaan itu, tulis singkat: akibat bila ya, akibat bila tidak,
bisa dibatalkan atau tidak, dan saranmu. Beberapa keputusan yang tidak saling menghalangi dikumpulkan di satu laporan.
Tanpa ACC yang dibutuhkan, lanjutkan kerja; jangan menunggu jawaban.

## Laporan pembaruan kit (ke pemelihara AgentForge)

Dipakai di akhir `KIT_UPDATE.md` (pembaruan kit di proyek). User meneruskannya ke pemelihara kit; hanya bagian yang
menyangkut kit yang ditulis, urusan aplikasi proyek tidak.

```
UNTUK PEMELIHARA KIT - <nama proyek>, AgentForge <versi lama> -> <versi baru>
1. Hasil: <diterapkan / sebagian / ditunda>; cabang + commit; tautan.
2. Uji: test_guards <n/n>, test_git_hooks <n/n>, sinkron_adapter <hasil>, cek_kit <hasil>, test_pagar_proyek <n/n atau tidak ada>.
3. Temuan kit (cacat, aturan bertentangan, positif palsu pagar): <butir + bukti> (atau "tidak ada").
4. Perbaikan lokal yang layak dibawa ke kit: <jalur diff di logs/> (atau "tidak ada").
5. Isi khusus proyek yang dipindah ke berkas proyek: <berkas -> tujuan> (atau "tidak ada").
6. Langkah 8B: <status per butir; yang butuh User + tautannya>.
7. Keputusan yang diminta dari User (soal kit): <butir + rekomendasi> (atau "tidak ada").
8. Kandidat pelajaran untuk kit (entri `docs/LESSONS.md` bertanda `Berlaku umum: ya` yang belum dilaporkan): <L-nnn + ringkasan> (atau "tidak ada").
```
