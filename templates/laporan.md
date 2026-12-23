# Templat laporan agent ke User (AGENTS.md 8B)

Dipakai untuk SETIAP laporan akhir task/sesi. Pendek dulu, detail belakangan. Bahasa sederhana; istilah teknis
dijelaskan singkat. Tanpa basa-basi, tanpa mengulang hal yang sudah dilaporkan.

```
UNTUK USER
Ringkasan:
- <hasil 1, satu kalimat>
- <hasil 2>
- <hasil 3> (maks 5 baris)

Butuh ACC: tidak
  (atau) Butuh ACC: ya, satu kartu per keputusan:
  - Apa: <tindakan persisnya, satu kalimat; kenapa masuk daftar AGENTS.md bagian 11>
  - Kalau ya: <akibatnya>. Kalau tidak: <akibatnya>
  - Bisa dibatalkan: <ya, caranya / tidak>
  - Biaya: <angka atau perkiraan / tidak ada>
  - Saran: <ya atau tidak, dan alasannya>

Link: <commit / compare / PR / berkas laporan di logs/>

Yang dipasang/diputuskan sendiri: <dependensi, alat Essential Stack, keputusan teknis> (atau "tidak ada")
Belum selesai / menunggu: <hal + alasan> (atau "tidak ada")
Skill UI (hanya bila tampilan berubah): <skill yang dipakai> (atau alasan tidak dipakai)

Detail:
<rincian teknis, hasil uji mentah singkat, berkas yang diubah>
```

Aturan:
1. Satu laporan = satu blok kode (tombol Copy muncul).
2. Bila tidak ada ACC yang dibutuhkan, tulis "Butuh ACC: tidak" dan lanjutkan kerja; jangan menunggu jawaban.
3. Hasil uji ditulis dengan angka (mis. "577/577 lulus"), bukan "semua aman".
4. Pertanyaan yang tidak menghalangi kerja dikumpulkan di sini, bukan dikirim di tengah pekerjaan.
5. Kartu ACC dipakai juga saat meminta ACC di tengah kerja, bukan hanya di laporan akhir.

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
8. Kandidat pelajaran untuk kit (entri `docs/LESSONS.md` bertanda `Berlaku umum: ya` yang belum dilaporkan; daftar: `python tools/kandidat_pelajaran.py`): <L-nnn + ringkasan> (atau "tidak ada").
```
