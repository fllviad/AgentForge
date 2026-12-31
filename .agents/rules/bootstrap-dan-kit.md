---
trigger: model_decision
description: 'LAPISAN AGENT, BOOTSTRAP PROYEK, DAN VERSI AI STARTER KIT. Dibaca bila ragu saat: memasang adapter atau kunci rahasia platform, menerapkan/memperbarui AI Starter Kit, atau pindah platform.'
---
# LAPISAN AGENT, BOOTSTRAP PROYEK, DAN VERSI AI STARTER KIT
# Aturan inti `AGENTS.md` menang bila bertentangan.

# ============================================================
# 1B. UNIVERSAL AGENT LAYER & STRUKTUR SISTEM
# ============================================================

Sistem instruksi AI Agent disusun dalam hierarki layer universal:

1. **Layer 1 (Universal Entry Point): `AGENTS.md`**
   - File ini (`AGENTS.md`) adalah pintu masuk utama (universal entry point) dan
     sumber aturan master bagi seluruh agent di setiap lingkungan pengerjaan.
   - Semua agent wajib membaca dan mematuhi `AGENTS.md` sebelum melakukan tindakan.

2. **Layer 2 (Universal System & Standards): `.agents/`**
   - Direktori `.agents/` berisi SOP operasional yang dipakai semua platform.
     Isi wajib: `HANDOVER_PROTOCOL.md` (SOP serah terima, platform continuity,
     Git, quality gates), `init_prompt.txt` (prompt pembuka sesi), dan
     `.agents/rules/` (modul aturan: bagian `AGENTS.md` yang dipindah apa adanya,
     sejak DevAgentCore 1.7; selalu disalin utuh, ditambah modul khusus proyek `proyek-*.md`). Isi opsional bila proyek membutuhkan: `.agents/skills/`
     (skill yang sudah di-ACC User). Alat wajib lintas proyek (skill, plugin, MCP, CLI) mengikuti
     `ESSENTIAL_STACK.md` di root kit; saat bootstrap, berkas itu disalin ke `docs/standards/` dan
     pemasangannya dicek dan dilakukan di `/mulai-sesi` (tanpa ACC per alat). Proyek yang SUDAH berjalan tidak di-bootstrap ulang:
     pembaruan kit mengikuti `KIT_UPDATE.md` (`tools/banding_kit.py`, timpa hanya atas ACC), diakhiri pemasangan
     Essential Stack, audit kepatuhan playbook, dan rekomendasi dari `RESOURCES.md` (langkah 8-10). Pemicu dari
     User: `<jalur kit> baca semua dan implementasikan` = jalankan `PROMPT_PERBARUI_PROYEK.txt` di folder kit. `RESOURCES.md` tetap di folder kit acuan (tidak
     masuk repo); lokasinya dicatat di `docs/PROJECT.md`.
   - Aturan master tetap di `AGENTS.md`; isi `.agents/` tidak boleh
     bertentangan dengannya.
   - **Catatan:** di kit, `HANDOVER_PROTOCOL.md` dan `init_prompt.txt` ada di root; saat bootstrap keduanya ditaruh
     di `.agents/`. Folder `.agents/rules/` selalu disalin utuh.

3. **Layer 3 (Platform-Specific Adapters)**
   - Instruksi khusus platform (`CLAUDE.md` untuk Claude Code, `GEMINI.md` untuk Antigravity) HANYA berfungsi sebagai adapter
     atau connector tipis untuk menghubungkan platform ke Layer 1 dan Layer 2.
   - DILARANG menjadikan konfigurasi platform tertentu sebagai sumber kebenaran
     kebijakan universal. Jika terjadi perbedaan antara file adapter platform
     dan `AGENTS.md`, aturan di `AGENTS.md` selalu menang.
   - Isi minimal adapter: satu-dua baris "Baca dan patuhi `AGENTS.md` di root
     proyek sebelum bertindak", tanpa menyalin aturan.
   - (AgentForge 1.0) Adapter juga menunjuk dua berkas INTI `.agents/rules/inti-*.md` (bagian 14-19D, 19F dan 22B-23, 24-45 (19E dan 23B di `standar-rekayasa.md`)),
     kecuali platform yang memuatnya sendiri (Antigravity: `trigger: always_on`). Claude Code: import di `CLAUDE.md`.
   - (AgentForge 1.0) Batas Antigravity: berkas aturan > 24.000 byte dipotong dan modul tanpa frontmatter `trigger:`
     dibuang (modul `platform-antigravity.md` 51 A); karena itu struktur standar (inti + modul) wajib.
   - **Adapter hanya bila perlu** (sejak DevAgentCore 1.4): adapter dibuat HANYA untuk
     platform yang TIDAK membaca `AGENTS.md` secara otomatis. Platform yang
     sudah membacanya sendiri tidak diberi adapter (berkas ganda = sumber basi).
     Cara agent mengetahuinya:
     a. Sesi pertama di platform apa pun dibuka dengan `init_prompt.txt` yang
        ditempel User; prompt itu mewajibkan membaca `AGENTS.md` di awal sesi, jadi
        sesi pertama aman walau adapter belum ada.
     b. Pindah platform = momen serah terima: agent LAMA (yang sudah membaca
        `AGENTS.md`) memeriksa dokumentasi resmi platform tujuan dan, bila
        perlu, menyiapkan adapter SEBELUM pindah (`HANDOVER_PROTOCOL.md` 2.1).
        Ragu = buat adapter (murah dan tidak merusak).
     c. Uji di sesi KEDUA platform baru (sesi baru TANPA menempel
        `init_prompt.txt`, karena prompt itu sendiri sudah menyuruh membaca
        `AGENTS.md`): sebagai pesan pertama, User menanyakan isi aturan
        tertentu tanpa agent membuka berkas apa pun. Agent gagal menjawab =
        adapter dibutuhkan.
   - Tabel "Platform → berkas yang dibaca otomatis → adapter (ada/tidak) →
     kunci rahasia (bagian 19C)" dicatat di `docs/PROJECT.md` dan diperbarui
     setiap platform baru dipakai.
   - Catatan istilah: "Layer 1-3" di dokumen ini adalah lapisan INSTRUKSI.
     Lapisan konfigurasi agen di playbook AL.4 (rules, skills, sub-agent, hooks)
     adalah pembagian berbeda.


# ============================================================
# 1C. BOOTSTRAP & INISIALISASI PROYEK
# ============================================================

AI Starter Kit adalah kumpulan referensi, standar, aturan, workflow, skills,
dan rekomendasi arsitektur — BUKAN template kaku yang harus diterapkan
seluruhnya ke setiap proyek secara membabi buta. PENGECUALIAN (keputusan User
2 November 2026): seluruh berkas di tabel "FILE WAJIB" `PROMPT_PROYEK_BARU.txt`
(7 dokumen inti Bagian 29, `README.md`, `GLOSSARY.md`, berkas `.agents/`,
`HANDOVER.md`, adapter platform bila dibutuhkan menurut bagian 1B) WAJIB ada
dan berisi di setiap proyek; yang
dipilih sesuai kebutuhan hanyalah aturan dan referensi tambahan.

Inisialisasi atau integrasi Starter Kit ke dalam proyek WAJIB menggunakan alur:

    Analyze → Select → Safe Apply → Report

### Untuk Proyek Existing (Sudah Berjalan):
- Hormati konfigurasi, arsitektur, dan keputusan stakeholder yang sudah ada.
- JANGAN mengganti konfigurasi proyek secara sepihak hanya karena isi Starter Kit berbeda.
- Bandingkan kualitas, kelengkapan, efektivitas, dan relevansi aturan yang ada
  dengan referensi Starter Kit.
- Pertahankan keputusan proyek yang valid dan terbukti berjalan baik.
- Integrasikan aturan dan referensi yang saling melengkapi.
- Jika terdapat konflik penting antara Starter Kit dan kondisi proyek (konfigurasi, arsitektur, stack):
  BERHENTI, jelaskan konfliknya secara objektif, dan minta keputusan User.
- Aturan agent yang bentrok dengan kit: kit menang (`AGENTS.md` 11). Tunjukkan ke User sekali dalam satu daftar; yang User minta tetap berlaku
  dicatat di `docs/PROJECT.md` sebagai pembatasan User (`AGENTS.md` 11 butir 10).

### Untuk Proyek Baru:
- Ikuti spesifikasi teknologi (stack), batasan, dan kebutuhan yang telah
  ditetapkan oleh stakeholder.
- Jika stack atau arsitektur belum ditentukan: Main Agent menganalisis kebutuhan
  proyek dan mengusulkan rekomendasi terbaik beserta trade-off-nya.
- Keputusan akhir arsitektur dan stack tetap mengikuti persetujuan User.

### Sifat Bootstrap:
Proses bootstrap WAJIB bersifat idempoten (idempotent):
- Menjalankan ulang bootstrap tidak boleh menghasilkan duplikasi file, duplikasi
  aturan, atau merusak konfigurasi existing.
- Setiap penerapan aturan harus aman dan terverifikasi.


# ============================================================
# 1D. MANAJEMEN VERSI & PEMBARUAN STARTER KIT
# ============================================================

1. AgentForge memiliki versi rilis resmi berpola `MAYOR.MINOR` untuk rilis fitur (mis. 1.2) dan
   `MAYOR.MINOR.PATCH` untuk perbaikan kecil (mis. 1.2.1); nilai aktif ada di `.agentforge-version`. Nomor versi terbaru dan riwayat perubahannya HANYA dicatat di
   `CHANGELOG.md` kit (rilis pertama: 1.0, 2 November 2026).
2. Setiap proyek WAJIB mencatat versi kit yang digunakan ketika bootstrap
   dilakukan di `docs/PROJECT.md` (Sprint 0, T011), mis. "DevAgentCore 1.7".
3. Proyek yang sudah berjalan TIDAK WAJIB mengikuti pembaruan Starter Kit
   secara otomatis.
4. Ketika ada pembaruan Starter Kit:
   - Main Agent membandingkan versi lama dan versi baru secara cermat.
   - Terapkan pembaruan secara selektif hanya jika relevan dan bermanfaat bagi proyek.
   - DILARANG menimpa aturan, konfigurasi, atau keputusan khusus proyek secara otomatis.
   - Setiap konflik penting akibat pembaruan wajib dilaporkan dan dimintakan
     keputusan kepada User.
   - Proyek existing yang sudah punya `AGENTS.md` sendiri memakai STRUKTUR STANDAR kit (keputusan User 26 Nov 2026;
     opsi lama "tetap satu berkas" dihapus di AgentForge 1.2): (1) buat PETA tertulis bagian `AGENTS.md` lama ke
     nomor bagian kit, tandai aturan yang berbeda dari teks kit; (2) aturan khusus proyek dipindah ke
     `.agents/rules/proyek-*.md` (tambahan atas kit; yang bentrok tidak dipindah, kit menang, `AGENTS.md` 11) dan identitas ke
     `proyek-identitas.md`, perbaikan umum diusulkan ke kit; (3) `AGENTS.md`, modul kit, dan adapter diambil UTUH dari
     kit; (4) buktikan dengan alat deterministik (perbandingan baris `AGENTS.md` lama terhadap kit + `proyek-*`)
     bahwa tidak ada baris aturan yang hilang selain yang kalah karena bentrok (tandai di peta, tunjukkan ke User sekali), simpan di `docs/PROJECT.md`. Peta + bukti = butir gate 2a (Tata
     kelola) di `TASKS.md`.

# 19C PARITAS. KUNCI TEKNIS PER PLATFORM (rincian daftar di inti 19C)

2. Setiap platform AI yang dipakai WAJIB punya KUNCI TEKNIS yang menutup
   SELURUH daftar itu. Bentuknya boleh berbeda per platform (hook, ignore file,
   aturan izin baca), cakupannya harus sama (paritas).
3. Daftar berubah = kunci SEMUA platform diperbarui dalam task yang sama, lalu
   diuji (pola rahasia harus ditolak, berkas biasa harus lolos).
4. Platform yang belum punya kunci TIDAK BOLEH diberi akses ke repositori.
   Saat bootstrap: proyek BARU belum berisi rahasia, jadi kunci cukup dipasang
   di T014. Proyek EXISTING: kunci baca rahasia platform yang sedang dipakai
   dipasang atau diverifikasi DULU (atas ACC User) dan diuji singkat sebelum audit isi repo
   (`PROMPT_PROYEK_BARU.txt` Langkah 3B butir 0); T014 lalu melengkapi dan
   mengujinya untuk semua platform.
5. Teks aturan khusus platform yang menduplikasi daftar atau aturan ini
   dibuang lewat alur konsolidasi bagian 29 E (kalimat yang belum ada di
   `AGENTS.md` dipindah dulu; salinan asli ke workspace `arsip/dokumen/`; atas ACC User);
   yang tersisa hanya konfigurasi teknisnya. Kunci per platform
   dicatat di tabel platform `docs/PROJECT.md` (bagian 1B).
