<!-- Pecahan playbook. Master utuh disimpan User di luar kit; jangan diedit di sini, buat ulang lewat tools/pecah_playbook.py --sumber <master>. -->

# PART 2B — AUDIT VER.CLAUDE & TABEL PERBANDINGAN v3.5 vs v4.0

**Audit date:** 2026-11-23  
**Metode:** v3.5 dibaca utuh, lalu dicocokkan dengan (a) teks aktual DevAgentCore 1.7 (`AGENTS.md` inti + 6 modul, `HANDOVER_PROTOCOL.md`, `TASKS.md`, `PROMPT_PROYEK_BARU.txt`), dan (b) sumber resmi untuk klaim yang bergantung waktu (NIST, OWASP, SLSA, W3C, dokumentasi Claude Code, pemberitaan PP 33/2026). Prinsip: **yang sudah benar dibiarkan apa adanya**; perubahan hanya untuk kesalahan, ketidakselarasan dengan AgentForge, atau celah.

## 2B.1 Ringkasan temuan atas v3.5
- **Yang sudah benar dan dipertahankan tanpa perubahan:** taksonomi blok A–AJ, prinsip inti, kategori OWASP Top 10:2025, ASVS 5.0.0, ISO/IEC 25010:2023 (9 karakteristik), level isolasi SQL, parameter Argon2id RFC 9106, AEAD, OIDC CI, transactional outbox/saga/fencing token, 3-2-1 + immutable backup, matriks keputusan AH, pemisahan aturan universal/kondisional AI, notifikasi kebocoran 3x24 jam, tanggal berlaku PP 33/2026, SLSA v1.2 (Nov 2025).
- **Kesalahan faktual yang dikoreksi:** (1) target sentuh 44x44 dilabeli WCAG 2.2 AA, padahal AA = 24x24 dan 44x44 = AAA; (2) kebijakan password "8–15 karakter" belum mengikuti NIST SP 800-63B-4 final (15 bila password satu-satunya faktor); (3) WCAG 2.2 disebut "Des 2024" tanpa menyebut status Rekomendasi W3C Okt 2023.
- **Ketidakselarasan dengan AgentForge yang dikoreksi:** (1) aturan badge lebih longgar dari `AGENTS.md` 22; (2) gerbang push merge-tree "terhadap basis cabang" vs AgentForge "terhadap default branch"; (3) AG.4 menyebut 8 gerbang tetapi hanya mendaftar 5; (4) larangan `git stash`, `--no-verify`, dan pembuatan PR via CLI dari AgentForge belum ada di playbook; (5) hierarki `AGENTS.md` vs playbook ditaruh satu tingkat tanpa aturan pemecah konflik.
- **Kebersihan dokumen:** jalur lokal pribadi (`C:\Users\...`) di Part 3 dihapus; emoji di matriks risiko dihapus sesuai preferensi User.
- **Celah yang ditambal:** keamanan agent coding sebagai permukaan serangan, context engineering, implementasi konkret Claude Code, integritas data bisnis (uang/waktu/audit), rantai pasok era AI (slopsquatting, pin action CI), CSRF/CORS/header, mutu & biaya fitur LLM, rincian teknis UU PDP/PP 33/2026, privasi di log, dan peta penerapan ke AgentForge.

## 2B.2 TABEL PERBANDINGAN PLAYBOOK (v3.5 ver.gemini vs v4.0 ver.claude)

| Area / Blok | Isi di v3.5 (lama) | Yang ditambahkan / diubah di v4.0 (ver.claude) | Jenis | Alasan teknis |
|---|---|---|---|---|
| Header & verifikasi | Daftar standar per 2026-11-22 | + OWASP Agentic Top 10 2026, NIST SP 800-63B-4, dokumentasi Claude Code; tanggal PP 33/2026 dipertegas; pasangan implementasi `AgentForge` | Tambah | Standar baru yang relevan langsung dengan vibecoding dan auth |
| 0.4 Hierarki | Playbook & `AGENTS.md` satu tingkat | Pembagian tegas: `AGENTS.md` = perilaku agent, playbook = mutu rekayasa; konflik → aturan lebih ketat sementara + lapor; pengecualian User dicatat | Ubah | Mencegah agent memilih aturan longgar diam-diam |
| 0.6 (baru) | — | Progressive disclosure: playbook dibaca per blok, tidak dimuat utuh | Tambah | Dokumen ±1.300 baris menghabiskan konteks bila dimuat tiap sesi |
| D.3 Badge | "Jangan background penuh yang mencolok" | Tanpa background sama sekali (sama dengan `AGENTS.md` 22); larangan emoji, ikon dari library | Koreksi | Selaras AgentForge + preferensi User |
| D.5 Aksesibilitas | Target 44x44 disebut syarat AA | AA = 24x24 (SC 2.5.8), 44x44 = AAA dipakai sebagai standar proyek; + 5 kriteria baru WCAG 2.2 | Koreksi + tambah | Kesalahan label standar |
| F.2 SSRF & webhook | Daftar IP dasar | + CGNAT, ULA, link-local, IPv4-mapped; validasi pasca-DNS & per redirect; HMAC waktu-konstan atas raw body; idempotensi event | Tambah | Bypass SSRF umum lewat IPv6/redirect |
| F.3 (baru) | — | CSRF, CORS, header keamanan minimum, batas ukuran/kompleksitas | Tambah | Kontrol web dasar yang belum eksplisit |
| H.2 Password | "8–15 karakter" | 15 bila satu-satunya faktor, 8 bila dengan MFA, ≥64 diizinkan, tanpa aturan komposisi; batas bawah Argon2id OWASP; batas 72 byte bcrypt | Koreksi + tambah | NIST SP 800-63B-4 final Agustus 2025 |
| H.3 JWT & sesi | Verifikasi klaim dasar | Allowlist algoritma server, validasi `kid`, rotasi refresh + deteksi pemakaian ulang, pencabutan sesi saat ganti password | Tambah | Serangan algorithm confusion & pencurian refresh token |
| I.3 | OWASP Top 10 + ASVS | Rujukan pelengkap LLM Top 10 & Agentic Top 10 | Tambah | Tiga daftar untuk tiga permukaan berbeda |
| I.5 Rahasia | Secret manager, OIDC, rotasi | Pemindaian berlapis (pre-commit, gerbang push, forge, riwayat); larangan rahasia di prompt/memori agent; rotasi oleh User | Tambah | Kebocoran rahasia lewat agent adalah risiko utama vibecoding |
| N.3 (baru) | — | Anti-slopsquatting, instal berbasis lockfile, `--ignore-scripts`, pin GitHub Actions ke SHA, masa tunggu rilis, AIBOM | Tambah | Serangan rantai pasok 2025–2026 menyasar paket & action CI |
| O.4 (baru) | — | Exit code dari berkas, karantina tes flaky, property-based test, tes wajib bisa merah, larangan melemahkan tes dirinci | Tambah | Pola kegagalan nyata di AgentForge 23B |
| P.3 Gerbang push | Gerbang 7 "basis cabang", gerbang 8 singkat | Gerbang 7 → default branch; gerbang 8 dirinci; sumber tunggal = modul 36B; alur PR HTML; tautan wajib | Koreksi + tambah | Selaras AgentForge 36B + preferensi User |
| P.4 Git destruktif | Force push, reset, hapus branch | + `git stash` di worktree, `--no-verify`, refspec `+`, `--mirror`, larangan mengakali hook | Tambah | Dari 43F & HANDOVER_PROTOCOL 4.4 |
| S.1 Telemetri | Log terstruktur, metrik, trace | Redaksi data pribadi/rahasia di log, log & backup tunduk UU PDP | Tambah | Log adalah sumber kebocoran data yang sering terlupa |
| V.2 UU PDP | Masa transisi, PP 33/2026, Pasal 46 | Rincian PP (225 pasal, denda hingga 2%, status Lembaga), data spesifik, data HR, DPIA, hak subjek data, transfer lintas negara termasuk API LLM, retensi; label status verifikasi | Tambah | Mengubah norma hukum menjadi kebutuhan teknis |
| Y.4 (baru) | — | Eval, patok versi model, keluaran terstruktur + validasi, batas biaya, privasi data ke LLM, keputusan otomatis, observabilitas AI | Tambah | Fitur AI butuh kontrol mutu & biaya, bukan hanya keamanan |
| AA.1 Waktu | Semua timestamp UTC | Pengecualian jadwal masa depan (lokal + zona IANA), tipe `DATE`, tiga zona waktu Indonesia | Tambah | Bug klasik shift/payroll |
| AC Matriks risiko | Emoji warna | Label teks; baris tambahan untuk konfigurasi agent (MCP, hook, settings) dan mode tanpa izin | Ubah + tambah | Preferensi User; konfigurasi agent = konfigurasi keamanan |
| AD.1 Dokumentasi | 7 dokumen inti + tata kelola | + `docs/standards/` playbook, `CLAUDE.md`, `.claude/`, `OPERATIONS.md` opsional; ancaman dicatat di `ARCHITECTURE.md` (bukan berkas baru) | Tambah | Implementasi tanpa menambah dokumen yang harus disinkronkan |
| AE.2 Izin agent | 12 baris izin | + 8 baris (baca rahasia, stash, no-verify, PR via CLI, MCP/hook, settings, mode tanpa izin, layanan eksternal) | Tambah | Menutup celah izin yang nyata di AgentForge |
| AF.3 Blok salin | Satu blok kode | + label tujuan `UNTUK <AGEN>` di baris pertama; satu blok = satu tujuan | Tambah | Preferensi User |
| AF.5 Stop conditions | 5 kondisi | + instruksi di dalam data, perintah ditolak hook, klaim subagen tanpa bukti, batas iterasi/biaya | Tambah | Pertahanan goal hijack & cascading failure |
| AG.4 Gerbang push | 6 butir (tidak lengkap) | 8 gerbang lengkap + langkah pasca-push | Koreksi | Daftar lama tidak sesuai judulnya |
| AJ | 25 commandments | 30 commandments (+5) | Tambah | Merangkum aturan baru yang tidak boleh ditawar |
| AK (baru) | — | Pemetaan ASI01–ASI10 ke kontrol AgentForge, trifecta mematikan, aturan MCP, sandbox & plan mode | Tambah | Agent coding adalah permukaan serangan |
| AL (baru) | — | Context engineering: inti kecil + modul, delegasi bacaan berat, bukti sebagai berkas, batas sesi, pemetaan tingkat model ke Claude Code | Tambah | Kepatuhan agent turun saat konteks penuh |
| AM (baru) | — | Fakta resmi Claude Code + lapisan yang dipasang (adapter, izin, hook, subagen, skill, git hook) | Tambah | Implementasi presisi untuk platform utama User |
| AN (baru) | — | Uang (desimal, pembulatan), waktu bisnis, jejak audit append-only, impor massal | Tambah | Relevan langsung untuk retail, HR/payroll, ERP |
| AO (baru) | — | Peta blok playbook → lokasi & jenis penegakan di AgentForge | Tambah | Menjawab "aturan ini dijaga di mana" |
| 0.7 (baru) | — | Umur panjang: satu isi banyak salinan (identik per versi), aturan versi, prinsip abadi vs fakta bertanggal + tabel tanggal cek, jadwal & pemicu tinjau | Tambah | Dokumen dipakai di setiap proyek bertahun-tahun; fakta bertanggal harus bisa diperbarui tanpa merusak prinsip |
| AM.3 (tambahan) | — | Tiga lapis perlindungan default branch; proteksi di server wajib | Tambah | Pagar lokal terbukti tidak pernah lengkap (3 putaran review) |
| AP (baru) | Maintenance tersebar di U/T/W; fase berakhir di Go Live | Peta fase ide→maintenance, CI minimum, infra minimum, kalender perawatan, insiden & hotfix | Tambah | Pemilik memegang proyek sampai maintenance; v3.5 tidak punya fase pasca rilis |
| Part 3 Referensi | 19 rujukan, satu berisi jalur lokal pribadi | Jalur lokal dihapus; + rujukan baru (Agentic Top 10, 800-63B-4, Claude Code, OpenSSF, JDIH) | Koreksi + tambah | Dokumen universal tidak memuat jalur pribadi |
| Part 4 Struktur repo | Struktur proyek target | + elemen ver.claude (`CLAUDE.md`, `.claude/`, `docs/standards/`, `tools/`) | Tambah | Sinkron dengan AgentForge 1.0 |

---

