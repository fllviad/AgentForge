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
| Data | Frekuensi | Lokasi (3-2-1) | Retensi | Restore drill terakhir | RTO/RPO aktual |
|---|---|---|---|---|---|
| [database utama] | [harian] | [...] | [...] | [YYYY-MM-DD] | [...] |

## 6. Insiden
- Tingkat: SEV-1 (layanan mati / data bocor), SEV-2 (fungsi utama terganggu), SEV-3 (gangguan kecil).
- Kebocoran data pribadi: pemberitahuan tertulis ke subjek data dan lembaga paling lambat 3 x 24 jam
  (UU PDP Pasal 46). Siapa yang memutuskan dan mengirim: [nama].
- Post-mortem tanpa menyalahkan: dicatat di `docs/SPRINT_LOG.md` + task perbaikan di `docs/TASKS.md`.

## 7. Kalender Perawatan (modul siklus-hidup-proyek.md bagian 50 D)
| Frekuensi | Butir | Berlaku? (bila tidak: alasan) | Terakhir dilakukan | Bukti |
|---|---|---|---|---|
| Mingguan | Alert, log error, uptime, backup sukses | [ya] | [YYYY-MM-DD] | [tautan] |
| Bulanan | Audit dependensi & patch; sertifikat/domain/kuota; biaya; akses akun | [ya] | [YYYY-MM-DD] | [...] |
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
