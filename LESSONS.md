# LESSONS.md (Pelajaran Proyek: Masalah, Penyebab, Solusi, Pencegah)

Catatan masalah yang SUDAH DISELESAIKAN beserta aturan pencegahnya, supaya agent dan User tidak mengulang kesalahan yang sama. Lokasi di proyek: `docs/LESSONS.md`. Masalah yang belum selesai bukan di sini: catat sebagai task/utang teknis di `docs/TASKS.md`; risiko yang sengaja diterima dicatat di daftar risiko `docs/PROJECT.md`; insiden besar ditulis lengkap sebagai postmortem (playbook Block T) dan entri di sini merujuknya.

## Kapan menulis entri
- WAJIB setelah: bug yang lolos ke data asli atau pengguna, insiden, review independen TIDAK LULUS, atau kesalahan yang terulang dua kali.
- JANGAN untuk: salah ketik, kesalahan sekali-jadi yang langsung dikoreksi dalam sesi yang sama.
- Entri ditulis oleh agent yang menyelesaikan perbaikan, pada task yang sama, sebelum task ditutup.

## Cara agent memakai dokumen ini
- Tidak dibaca utuh setiap task (hemat konteks). Sebelum menyentuh suatu area, cari entri berlabel area itu dengan `grep -n "^- Label:.*database" docs/LESSONS.md` (ganti `database` dengan area yang disentuh; pola `^- Label:` supaya baris legenda di atas tidak ikut cocok) dan ikuti aturan pencegahnya.
- Pelajaran yang berlaku umum diusulkan naik ke kit lewat blok "UNTUK PEMELIHARA KIT" di laporan (templat `docs/standards/laporan.md`). Kenaikan ke aturan proyek (`.agents/rules/proyek-*.md`) atau ke kit hanya atas persetujuan User; tidak otomatis, supaya aturan tidak membengkak.
- Entri yang sudah tidak berlaku tidak dihapus: tandai `Status: usang` beserta alasannya.

## Label area (pakai yang ada; tambah bila perlu)
`database` `migrasi` `waktu` `uang` `galat` `keamanan` `tes` `konkurensi` `ui` `deploy` `alat` `agent` `proses`

---

## Format entri

### L-001: [judul singkat, menyebut pola kegagalan, bukan gejala]
- Tanggal: YYYY-MM-DD
- Label: `[area]`, `[area]`
- Masalah: apa yang terjadi dan dampaknya (siapa/apa yang terdampak).
- Penyebab: akar masalah (bukan gejala); sebutkan bila disebabkan agent.
- Solusi: apa yang diubah.
- Aturan pencegah: kalimat yang bisa langsung diikuti agent ("Fungsi bernama cek/status tidak boleh menulis"), bukan nasihat umum.
- Bukti: komit, tes pengunci, task, ADR, atau postmortem.
- Status: berlaku | usang (alasan) | dinaikkan ke kit/aturan proyek (versi/tanggal)

---

## Entri

(belum ada)
