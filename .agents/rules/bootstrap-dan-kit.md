---
trigger: model_decision
description: 'LAPISAN AGENT, BOOTSTRAP PROYEK, DAN VERSI AI STARTER KIT. Wajib dibaca bila: Memasang adapter platform, menerapkan/memperbarui AI Starter Kit, atau pindah platform.'
---
# LAPISAN AGENT, BOOTSTRAP PROYEK, DAN VERSI AI STARTER KIT
# Modul aturan DevAgentCore 1.7 (dipindah dari AGENTS.md; isi diubah 14 Nov 2026 sebelum penerimaan, lihat CHANGELOG). Nomor bagian dipertahankan.
# Aturan inti `AGENTS.md` menang bila bertentangan. Wajib dibaca bila: Memasang adapter platform, menerapkan/memperbarui AI Starter Kit, atau pindah platform.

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
     sejak DevAgentCore 1.7; kecuali proyek existing yang memilih opsi (a) 1D (pilihan dicatat dulu di `docs/SPRINT_LOG.md` atau laporan 3B, lalu disalin ke `docs/PROJECT.md` saat T011): modul tidak disalin). Isi opsional bila proyek membutuhkan: `.agents/skills/`
     (skill yang sudah di-ACC User). Alat wajib lintas proyek (skill, plugin, MCP, CLI) mengikuti
     `ESSENTIAL_STACK.md` di root kit; saat bootstrap, berkas itu disalin ke `docs/standards/` dan
     pemasangannya dicek dan dilakukan di `/mulai-sesi` (tanpa ACC per alat). Proyek yang SUDAH berjalan tidak di-bootstrap ulang:
     pembaruan kit mengikuti `KIT_UPDATE.md` (`tools/banding_kit.py`, timpa hanya atas ACC), diakhiri pemasangan
     Essential Stack, audit kepatuhan playbook, dan rekomendasi dari `RESOURCES.md` (langkah 8-10). Pemicu dari
     User: `<jalur kit> baca semua dan implementasikan` = jalankan `PROMPT_PERBARUI_PROYEK.txt` di folder kit. `RESOURCES.md` tetap di folder kit acuan (tidak
     masuk repo); lokasinya dicatat di `docs/PROJECT.md`.
   - Aturan master tetap di `AGENTS.md`; isi `.agents/` tidak boleh
     bertentangan dengannya.
   - **Catatan Penting**: Di kit acuan AI_Starter_Kit, hanya `.agents/rules/`
     (6 modul aturan) yang ada secara fisik. `HANDOVER_PROTOCOL.md` dan
     `init_prompt.txt` masih berada di root kit untuk kesederhanaan katalog;
     keduanya baru ditaruh di `.agents/` saat proses bootstrap proyek target.
     Saat bootstrap, folder `.agents/rules/` ikut disalin utuh ke proyek target
     (kecuali proyek existing yang memilih opsi (a) 1D (pilihan dicatat dulu di `docs/SPRINT_LOG.md` atau laporan 3B, lalu disalin ke `docs/PROJECT.md` saat T011)). Untuk opsi (a), gate Sprint 0 memeriksa bahwa `AGENTS.md`
     proyek memuat bagian-bagian yang diwakili modul (tanpa tabel indeks).

3. **Layer 3 (Platform-Specific Adapters)**
   - Instruksi khusus platform (seperti `CLAUDE.md`, `GEMINI.md`, `.cursorrules`,
     `.github/copilot-instructions.md`, dll.) HANYA berfungsi sebagai adapter
     atau connector tipis untuk menghubungkan platform ke Layer 1 dan Layer 2.
   - DILARANG menjadikan konfigurasi platform tertentu sebagai sumber kebenaran
     kebijakan universal. Jika terjadi perbedaan antara file adapter platform
     dan `AGENTS.md`, aturan di `AGENTS.md` selalu menang.
   - Isi minimal adapter: satu-dua baris "Baca dan patuhi `AGENTS.md` di root
     proyek sebelum bertindak", tanpa menyalin aturan.
   - (AgentForge 1.0) Adapter juga menunjuk dua berkas INTI `.agents/rules/inti-*.md` (bagian 14-19F dan 22B-45),
     kecuali platform yang memuatnya sendiri (Antigravity: `trigger: always_on`). Claude Code: import di `CLAUDE.md`.
   - (AgentForge 1.0) Batas Antigravity: berkas aturan > 24.000 byte dipotong dan modul tanpa frontmatter `trigger:`
     dibuang (modul `platform-antigravity.md` 51 A). Akibatnya proyek existing yang memakai Antigravity JANGAN
     memilih opsi (a) 1D (satu berkas `AGENTS.md` besar); pilih opsi (b) atau pola modul kit.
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
- Jika terdapat konflik penting antara aturan Starter Kit dan kondisi proyek:
  BERHENTI, jelaskan konfliknya secara objektif, dan minta keputusan User.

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

1. AI Starter Kit memiliki versi rilis resmi berpola `MAYOR.MINOR` (mis. 1.0,
   1.1, 2.0). Nomor versi terbaru dan riwayat perubahannya HANYA dicatat di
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
   - Proyek existing yang sudah punya `AGENTS.md` sendiri memilih satu dari dua opsi:
     (a) tetap satu berkas: modul `.agents/rules/` TIDAK disalin dan `AGENTS.md` proyek
     tidak memakai tabel indeks modul; atau (b) pakai pola modul: salin `.agents/rules/`
     dan tabel indeks DAN hapus bagian yang sama dari `AGENTS.md` proyek (atas ACC User),
     lalu periksa dengan alat deterministik bahwa tidak ada baris yang hilang dan tidak
     ada aturan ganda. Prosedur opsi (b), 3 langkah tegas:
     (1) Buat PETA tertulis (tabel) bagian `AGENTS.md` lama ke nomor bagian kit (inti atau
     modul) dan tandai aturan proyek yang berbeda dari teks kit; aturan khusus proyek
     dipertahankan di blok khusus proyek di `AGENTS.md` atau modul khusus proyek, tidak ditimpa.
     (2) Salin `.agents/rules/` dan tabel indeks, lalu pindahkan bagian sesuai peta.
     (3) Buktikan dengan alat deterministik (mis. perbandingan baris gabungan inti+modul
     terhadap `AGENTS.md` lama) bahwa tidak ada baris yang hilang dan tidak ada aturan
     ganda selain judul dan petunjuk indeks; simpan bukti di `docs/PROJECT.md` atau laporan 1D.
     "Peta + bukti tanpa selisih" adalah butir gate 2a (Tata kelola) di `TASKS.md` (Quality Gate Sprint 0).
     Prosedur opsi (a), 3 langkah: (1) buat PETA nomor bagian kit ke bagian `AGENTS.md` proyek
     (bagian 1B-1D, 20-22, 26-33, 36B, 43-44 dan lainnya yang diwakili modul); (2) bila ada
     bagian kit yang belum ada di `AGENTS.md` proyek, tambahkan ke sana (atas ACC, bagian 11)
     dan hapus/ganti rujukan "(modul xxx)" serta paragraf indeks modul yang menunjuk modul
     yang tidak ada; (3) bukti: pencarian judul tiap bagian di `AGENTS.md` proyek, disimpan di
     `docs/PROJECT.md` (atau `docs/SPRINT_LOG.md` dulu bila `PROJECT.md` belum ada). Bukti ini
     adalah bagian butir gate 2a (Tata kelola) untuk opsi (a).
     Pilihan (a)/(b) dicatat dulu di `docs/SPRINT_LOG.md` (atau laporan 3B), lalu disalin ke
     `docs/PROJECT.md` saat T011.
