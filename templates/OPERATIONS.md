# OPERATIONS.md — Runbook Operasional [NAMA PROYEK]

> Templat OPSIONAL AgentForge (Playbook Block S.3, T, W). Dibuat di Sprint Hardening & Go Live
> HANYA bila aplikasi berjalan di produksi. Bukan dokumen status task (status tetap di `docs/TASKS.md`).
> Tanpa nilai rahasia: sebut NAMA variabel / lokasi secret manager, bukan nilainya.

## 0. Halaman untuk User (sejak AgentForge 1.9.1)
Bagian yang dibaca pemilik aplikasi; sisanya untuk agent. Agent mengisi tautannya sebelum Go Live dan menuntun User memakainya. Angka batas di
bawah adalah nilai awal: sesudah sebulan, sesuaikan dengan angka normal aplikasi ini.

### 0A. Cek rutin
Pemantau mengirim pemberitahuan ke HP, jadi tidak perlu membuka apa pun setiap hari. Mingguan sekitar 10 menit:
| Kapan | Yang dicek | Di mana | Normal | Bertindak bila |
|---|---|---|---|---|
| Ada pemberitahuan | Aplikasi mati | [pemantau di luar server: tautan] | tidak ada pemberitahuan | mati lebih dari 5 menit: bagian 6A |
| Ada pemberitahuan, atau mingguan | Tugas terjadwal berjalan ([mis. kirim pengingat]; coret bila tidak ada) | [pemantau tugas atau catatan jalan terakhir: tautan] | jalan terakhir sesuai jadwal | webnya hidup tetapi tugasnya berhenti: minta agent membaca log layanan tugas itu, lalu menyalakannya lagi; bukan rollback |
| Mingguan | Cadangan data | [lokasi cadangan di luar server: tautan] | yang terbaru paling lama [24 jam], ukurannya tidak tiba-tiba mengecil | lebih tua dari itu atau mengecil: perbaiki hari itu juga |
| Mingguan | Disk server | [panel penyedia: tautan; tidak tampil di sana: `df -h` di server] | di bawah 70% | 80%: kosongkan minggu ini (7A langkah 2). 90%: hari ini, karena disk penuh bisa mematikan database |
| Mingguan | Memori dan CPU | [panel penyedia: tautan; tidak tampil di sana: `free -m` di server] | naik turun, tidak menempel di atas | di atas 85% lebih dari satu jam: minta agent mencari sebabnya |
| Mingguan | Galat dan keluhan | ekspor ke `logs/produksi/` (samarkan dulu data pelanggan), lalu `/cek-produksi` | jumlahnya tidak naik | galat baru, atau naik dua kali lipat |
| Bulanan | Masa berlaku | [domain: tautan], [sertifikat HTTPS: tautan], [kuota dan kartu layanan] | domain lebih dari 30 hari, sertifikat lebih dari 14 hari | kurang dari itu: perpanjang hari ini |
| Bulanan | Tagihan dan akun | [halaman tagihan: tautan] | sesuai perkiraan | naik tanpa sebab, atau ada akun yang tidak dikenal |
| Bulanan | Perawatan server | bagian 7A | selesai dan dicatat di bagian 7 | belum dikerjakan lebih dari sebulan |
| Tiap tiga bulan | Cadangan benar-benar bisa dipulihkan | dipulihkan ke tempat UJI yang terpisah, dituntun agent. JANGAN menekan Restore di server yang sedang dipakai: data terbaru tertimpa | pulih tanpa galat, dicatat di bagian 5 | gagal: cadangan dianggap tidak ada sampai diperbaiki |

### 0B. Sesudah setiap deploy
1. **15 menit pertama.** Buka [url] dari HP memakai data seluler (bukan Wi-Fi kantor). Login dengan akun uji, lalu jalankan satu alur utama sampai
   selesai: [mis. buat pesanan sampai tersimpan]. Beri nama "UJI" dan batalkan sesudahnya supaya tidak ikut laporan: [cara membatalkan]. Versi yang tampil sama dengan yang dirilis. Ada yang gagal: bila rilis ini
   mengubah database, tanya agent dulu; bila tidak, kembalikan versi lama (bagian 4), baru cari sebabnya. Jangan memperbaiki langsung di server.
2. **1 jam.** Galat di log tidak bertambah, pemantau tetap hijau, memori tidak terus naik.
3. **Besok paginya.** Cadangan semalam berhasil, dan tugas terjadwal ([mis. kirim pengingat]) berjalan.
4. **Minggu pertama sesudah Go Live atau rilis besar.** Lihat galat, disk, dan keluhan setiap hari. Hari ke-7 tanpa masalah baru = pindah ke cek rutin 0A.

## 1. Identitas Layanan
| Item | Isi |
|---|---|
| Pemilik layanan (User) | [nama] |
| URL produksi / staging | [url] / [url] |
| Hosting & region | [penyedia, region, negara — juga dicatat di ARCHITECTURE.md bagian 4] |
| Dashboard monitoring / log | [tautan] |
| Kontak eskalasi | [nama + kanal] |

## 2. Target Layanan
| SLI | SLO | Jendela | Alert (burn rate) |
|---|---|---|---|
| [mis. % request sukses] | [mis. 99,5%] | 30 hari | [cepat: 1 jam / lambat: 6 jam] |

## 3. Alert & Tindakan
| Alert | Arti | Tindakan pertama | Kapan eskalasi |
|---|---|---|---|
| [nama alert] | [...] | [restart / rollback / scale / maintenance mode] | [...] |

## 4. Deploy & Rollback
- Cara deploy: [langkah singkat; deploy produksi butuh ACC User]
- Cara rollback: [langkah; kapan terakhir diuji: YYYY-MM-DD]
- Migrasi database: [prosedur expand/contract; backup terverifikasi sebelum migrasi]

## 5. Backup & Pemulihan
Target: RTO (lama maksimal mati) [mis. 4 jam] / RPO (data maksimal hilang) [mis. 24 jam]. Daftar "Kesiapan pulih":
modul siklus-hidup-proyek.md bagian 50 C.2.
| Data | Frekuensi | Lokasi (3-2-1-1-0) | Retensi | Restore drill terakhir | RTO/RPO aktual |
|---|---|---|---|---|---|
| [database utama] | [harian] | [di server + di luar penyedia server + salinan immutable] | [7 harian + 4 mingguan] | [YYYY-MM-DD] | [...] |
| [volume berkas: unggahan, media] | [harian] | [...] | [...] | [YYYY-MM-DD] | [...] |
- Kredensial backup: [akun/kunci terpisah dari server produksi; server tidak bisa menghapus backup]
- Bahan bangun ulang di repo: [compose, skrip backup, skrip pemantau, crontab: jalur di repo]
- Gladi bangun ulang di server baru terakhir: [YYYY-MM-DD, durasi = RTO nyata]

## 6. Insiden
- Tingkat: SEV-1 (layanan mati / data bocor), SEV-2 (fungsi utama terganggu), SEV-3 (gangguan kecil).
- Kebocoran data pribadi: pemberitahuan tertulis ke subjek data dan lembaga paling lambat 3 x 24 jam
  (UU PDP Pasal 46). Siapa yang memutuskan dan mengirim: [nama].
- Post-mortem tanpa menyalahkan: dicatat di `docs/SPRINT_LOG.md` + task perbaikan di `docs/TASKS.md`.

## 6A. Server down
Perintah di bawah dijalankan User (atau agent atas ACC per tindakan, modul 50 C.2 butir 6); agent membaca keluaran
yang ditempel. Jangan berasumsi penyedia yang salah sebelum langkah 1.
1. Pastikan apa yang mati (5-10 menit). Bentuk galat menunjuk letak masalah:
   | Gejala | Artinya | Cek berikutnya |
   |---|---|---|
   | Timeout / tidak tersambung | server atau jaringan penyedia | halaman status penyedia: [url]; ping/traceroute |
   | 502/504 instan dari reverse proxy | server hidup, aplikasi mati | status container/layanan, log aplikasi |
   | 502/504 lambat (puluhan detik) | aplikasi macet (memori/CPU/disk) | memori, CPU, disk, jumlah proses |
   | 502/504 lambat, ping hidup, SSH macet, log bolong | bisa juga VM tertahan di host penyedia | konsol web dan halaman status penyedia; tanyakan ke dukungan penyedia |
   | Galat 52x Cloudflare | Cloudflare tidak bisa menjangkau server asal | sama dengan baris timeout/502 di atas |
   Perintah diagnosa baca-saja proyek ini: [mis. `curl -sS -o /dev/null -w "%{http_code} %{time_total}" <url>`,
   `docker ps -a` (tanpa `-a` layanan yang mati tidak tampil), `free -m`, `df -h`, `docker logs --tail 200 <layanan>`]
2. Kabari pengguna: [kanal / halaman status / templat pesan singkat].
3. Masuk: SSH [host]. Bila ditolak (mis. "Exceeded MaxStartups"), JANGAN mencoba SSH berulang (menambah antrean);
   pakai konsol web/VNC penyedia: [cara masuk, sudah dicoba YYYY-MM-DD].
4. Data: bila backup di luar server terbaru LEBIH TUA dari RPO, salin backup terbaru ke luar server DULU sebelum
   memperbaiki apa pun. Bila masih dalam RPO, langsung ke langkah 5. Lokasi backup luar: [...].
5. Pulihkan cara tercepat: restart layanan, kosongkan disk (cara aman: 7A langkah 2), bebaskan memori, rollback (bagian 4).
6. Batas waktu: [mis. 2-4 jam, sesuai RTO]. Lewat batas: bangun ulang di penyedia lain dari backup (bagian 5), lalu
   pindahkan DNS (TTL pendek). Langkah ini CRITICAL: ACC User.
7. Setelah pulih: post-mortem singkat (penyebab, durasi, data hilang, pencegahan) seperti bagian 6.

## 7. Kalender Perawatan (modul siklus-hidup-proyek.md bagian 50 D)
| Frekuensi | Butir | Berlaku? (bila tidak: alasan) | Terakhir dilakukan | Bukti |
|---|---|---|---|---|
| Mingguan | Alert, log error, uptime, disk & memori, backup sukses | [ya] | [YYYY-MM-DD] | [tautan] |
| Bulanan | Audit dependensi & patch; sertifikat/domain/kuota; biaya & tagihan cloud; akses akun; Search Console (indeks, 404, Core Web Vitals) bila web publik | [ya] | [YYYY-MM-DD] | [...] |
| Bulanan | Perawatan server (7A) | [ya / tidak berlaku: hosting terkelola] | [YYYY-MM-DD] | [...] |
| Triwulanan | Restore drill; uji pagar; EOL runtime/DB; rotasi rahasia (oleh User); kinerja | [ya] | [YYYY-MM-DD] | [...] |
| Semesteran | Bandingkan kit & playbook terbaru; ancaman & DPIA; runbook & DR | [ya] | [YYYY-MM-DD] | [...] |

## 7A. Perawatan server bulanan (hanya bila mengurus server sendiri, mis. VPS)
Contoh perintah untuk Ubuntu/Debian dengan Docker; sesuaikan dengan server ini. Dijalankan User, atau agent dengan ACC per tindakan (modul 50 C.2
butir 6). Kerjakan di jam sepi, sesudah cadangan hari itu berhasil dan disalin ke luar server. Cadangan gagal karena disk penuh: kerjakan dulu butir
pertama langkah 2, lalu cadangkan.
1. **Lihat dulu, tidak mengubah apa pun:** `df -h` (disk), `free -m` (memori), `docker ps -a` (semua layanan `Up`; `Exited`, `Restarting`, atau
   `Up (unhealthy)` = ada yang bermasalah, kecuali tugas sekali jalan seperti migrasi; tanpa `-a` yang mati tidak tampil), `docker system df` (ruang yang dipakai Docker), `ls /var/run/reboot-required` (berkasnya ada = server perlu restart).
2. **Kosongkan disk bila 80% ke atas.** Lakukan SEBELUM pembaruan sistem, karena pembaruan memakai ruang. Urut dari yang paling aman, cek `df -h` tiap langkah:
   - `sudo apt clean` (sisa unduhan), `sudo journalctl --vacuum-size=500M` (log sistem lama), `docker builder prune` (sisa build), `docker image prune`
     (image tanpa tag; lewati bila versi lama untuk rollback di server ini tidak diberi tag).
   - Image versi lama: `docker image ls`, lalu `docker image rm <ID>` satu per satu. Sisakan versi yang berjalan dan satu versi sebelumnya untuk rollback.
   - Masih penuh, atau disk sudah 90%: tempel hasil `df -h`, `docker system df`, dan `sudo du -sh /var/lib/docker/containers` (log container) ke agent
     sebelum menghapus yang lain. Jangan menghapus berkas database atau unggahan dengan tangan.
   - JANGAN `docker image prune -a` atau `docker system prune -a` (versi untuk rollback ikut hilang), dan JANGAN `docker volume prune` atau `--volumes` (volume yang
     sedang tidak dipakai container ikut terhapus, dan itu bisa berisi data).
3. **Pembaruan sistem:** siapkan dulu jalur konsol penyedia (6A langkah 3), lalu `sudo apt update && sudo apt upgrade`. Bila ditanya soal berkas konfigurasi,
   pertahankan versi yang terpasang; ragu = tanya agent. Cek lagi `ls /var/run/reboot-required`; ada = `sudo reboot`. Sesudahnya, dengan atau tanpa restart, jalankan
   lagi `docker ps -a` dan 0B langkah 1, karena pembaruan Docker juga bisa mematikan layanan. Ada yang mati: bagian 6A, bukan rollback aplikasi. Naik versi besar
   sistem operasi bukan bagian dari ini; buat task.
4. **Log container** bisa tumbuh tanpa batas. Cukup diatur sekali: minta agent menambah `max-size` dan `max-file` di bagian `logging` berkas compose di repo, lalu
   deploy seperti biasa. Jangan mengubahnya langsung di server, karena tertimpa deploy berikutnya.
5. **Akses:** `ss -tlnp` (hanya port yang seharusnya terbuka), `last -n 20` (login yang tidak dikenal = bagian 6), `sudo fail2ban-client status` (masih berjalan).
6. Catat tanggal dan hasilnya di tabel bagian 7.

## 8. Sinyal Produksi & Umpan Balik (modul siklus-hidup-proyek.md bagian 50 D2)
Dari mana agent tahu aplikasi bermasalah di tangan pengguna. Isi hanya sumber yang benar-benar ada.
| Sumber sinyal | Cara mengambil (ekspor/berkas, bukan akses langsung agent ke produksi) | Jadwal cek | Penanggung jawab |
|---|---|---|---|
| Log error / crash | [mis. ekspor log aplikasi ke `logs/produksi/<tanggal>/`] | [mingguan] | [User mengekspor, agent membaca] |
| Keluhan pengguna | [mis. salinan pesan/tiket ke `logs/produksi/keluhan.md`] | [mingguan] | [...] |
| Kinerja / uptime | [mis. tangkapan dashboard] | [mingguan] | [...] |

## 9. Rahasia & Akses
| Rahasia (nama variabel) | Disimpan di | Pemilik rotasi | Rotasi terakhir |
|---|---|---|---|
| [DB_PASSWORD] | [secret manager] | User | [YYYY-MM-DD] |
