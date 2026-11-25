<!-- Pecahan playbook. Master utuh disimpan User di luar kit; jangan diedit di sini, buat ulang lewat tools/pecah_playbook.py --sumber <master>. -->

# BLOCK W — BACKUP, 3-2-1 STRATEGY, IMMUTABLE STORAGE & RESTORE DRILLS

## W.1 RPO & RTO definitions
- **RPO (Recovery Point Objective):** batas toleransi kehilangan data maksimum dalam satuan waktu.
- **RTO (Recovery Time Objective):** target durasi pemulihan sistem hingga kembali melayani pengguna.

## W.2 Backup strategy & Ransomware protection
- Terapkan strategi **3-2-1**: minimal **3** salinan data, pada **2** media penyimpanan berbeda, dengan **1** salinan di lokasi fisik / cloud region terpisah (*Off-site*).
- **Ransomware Protection (Immutable Backups):** amankan salinan backup menggunakan Object Lock (WORM / Write Once Read Many) yang tidak dapat dihapus atau diubah selama retensi.
- **Restore Drills (Uji Pemulihan):** backup yang belum pernah diuji pemulihannya adalah ilusi. Lakukan latihan pemulihan data (*restore drill*) secara berkala (minimal 1 kuartal sekali) untuk mengukur durasi pemulihan aktual terhadap target RTO.

---

