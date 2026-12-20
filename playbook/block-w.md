<!-- Pecahan playbook. Master utuh disimpan User di luar kit; jangan diedit di sini, buat ulang lewat tools/pecah_playbook.py --sumber <master>. -->

# BLOCK W — BACKUP, 3-2-1 STRATEGY, IMMUTABLE STORAGE & RESTORE DRILLS

## W.1 RPO & RTO definitions
- **RPO (Recovery Point Objective):** batas toleransi kehilangan data maksimum dalam satuan waktu.
- **RTO (Recovery Time Objective):** target durasi pemulihan sistem hingga kembali melayani pengguna.

## W.2 Backup strategy & Ransomware protection
- Terapkan strategi **3-2-1**: minimal **3** salinan data, pada **2** media penyimpanan berbeda, dengan **1** salinan di lokasi fisik / cloud region terpisah (*Off-site*).
- **Ransomware Protection (Immutable Backups):** amankan salinan backup menggunakan Object Lock (WORM / Write Once Read Many) yang tidak dapat dihapus atau diubah selama retensi.
- **Restore Drills (Uji Pemulihan):** backup yang belum pernah diuji pemulihannya adalah ilusi. Lakukan latihan pemulihan data (*restore drill*) secara berkala (minimal 1 kuartal sekali) untuk mengukur durasi pemulihan aktual terhadap target RTO.
- **3-2-1-1-0 (sejak 1.5.0):** 3-2-1 di atas ditambah **1** salinan immutable/offline dan **0** galat saat uji pulih. Salinan di luar server berarti di luar PENYEDIA server, bukan VM lain di penyedia yang sama.
- **Semua data persisten:** database DAN volume berkas (unggahan, media, lampiran). Uji pulih memeriksa berkas ikut kembali.
- **Retensi berlapis:** mis. 7 harian + 4 mingguan, agar kerusakan yang terlambat ketahuan masih bisa dipulihkan.
- **Kredensial backup terpisah:** akun/kunci penulis backup tidak bisa menghapus backup lama, dan server produksi yang dibobol tidak memegang kunci untuk menghapusnya.
- **Gladi bangun ulang:** selain restore data, bangun ulang SELURUH server di mesin baru dari repo + backup sekali sebelum Go Live; durasinya adalah RTO nyata. Runbook "Server down": templat `OPERATIONS.md` 6A.

---

