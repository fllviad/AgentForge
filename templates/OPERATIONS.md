# OPERATIONS.md — Runbook Operasional [NAMA PROYEK]

> Templat OPSIONAL AgentForge (Playbook Block S.3, T, W). Dibuat di Sprint Hardening & Go Live
> HANYA bila aplikasi berjalan di produksi. Bukan dokumen status task (status tetap di `docs/TASKS.md`).
> Tanpa nilai rahasia: sebut NAMA variabel / lokasi secret manager, bukan nilainya.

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
   `docker ps`, `free -m`, `df -h`, `docker logs --tail 200 <layanan>`]
2. Kabari pengguna: [kanal / halaman status / templat pesan singkat].
3. Masuk: SSH [host]. Bila ditolak (mis. "Exceeded MaxStartups"), JANGAN mencoba SSH berulang (menambah antrean);
   pakai konsol web/VNC penyedia: [cara masuk, sudah dicoba YYYY-MM-DD].
4. Data: bila backup di luar server terbaru LEBIH TUA dari RPO, salin backup terbaru ke luar server DULU sebelum
   memperbaiki apa pun. Bila masih dalam RPO, langsung ke langkah 5. Lokasi backup luar: [...].
5. Pulihkan cara tercepat: restart layanan, kosongkan disk, bebaskan memori, rollback (bagian 4).
6. Batas waktu: [mis. 2-4 jam, sesuai RTO]. Lewat batas: bangun ulang di penyedia lain dari backup (bagian 5), lalu
   pindahkan DNS (TTL pendek). Langkah ini CRITICAL: ACC User.
7. Setelah pulih: post-mortem singkat (penyebab, durasi, data hilang, pencegahan) seperti bagian 6.

## 7. Kalender Perawatan (modul siklus-hidup-proyek.md bagian 50 D)
| Frekuensi | Butir | Berlaku? (bila tidak: alasan) | Terakhir dilakukan | Bukti |
|---|---|---|---|---|
| Mingguan | Alert, log error, uptime, backup sukses | [ya] | [YYYY-MM-DD] | [tautan] |
| Bulanan | Audit dependensi & patch; sertifikat/domain/kuota; biaya & tagihan cloud; akses akun; Search Console (indeks, 404, Core Web Vitals) bila web publik | [ya] | [YYYY-MM-DD] | [...] |
| Triwulanan | Restore drill; uji pagar; EOL runtime/DB; rotasi rahasia (oleh User); kinerja | [ya] | [YYYY-MM-DD] | [...] |
| Semesteran | Bandingkan kit & playbook terbaru; ancaman & DPIA; runbook & DR | [ya] | [YYYY-MM-DD] | [...] |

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
