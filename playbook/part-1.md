<!-- Pecahan playbook. Master utuh disimpan User di luar kit; jangan diedit di sini, buat ulang lewat tools/pecah_playbook.py --sumber <master>. -->

# PART 1 — SOFTWARE ENGINEERING PLAYBOOK v4.0 ver.claude (MASTER STANDARD)

# 0. PURPOSE, SCOPE, AND HOW TO USE THIS DOCUMENT

## 0.1 Purpose
Dokumen ini merupakan standar rekayasa perangkat lunak universal (*Master Engineering Standard*) yang menggabungkan prinsip dasar SDLC, arsitektur enterprise modern, keamanan siber ketat, kepatuhan hukum, serta tata kelola operasional rekayasa berbantuan AI (*AI-assisted / Vibecoding*).

Tujuan utama:
- Memastikan software memecahkan masalah bisnis dengan benar, terukur, dan berkelanjutan.
- Menjaga integritas data, konsistensi skema database, dan kemampuan disaster recovery.
- Melindungi pengguna, credentials, rahasia sistem, dan infrastruktur.
- Menerapkan batasan otonomi yang aman (*Autonomy with Guardrails*) bagi AI Agent.
- Menegakkan prinsip bukti nyata di atas klaim naratif (*Evidence over Claims*).

## 0.2 Kata kunci normatif (RFC 2119 / RFC 8174)
- **MUST / WAJIB:** persyaratan absolut yang harus dipenuhi tanpa pengecualian.
- **MUST NOT / DILARANG:** larangan mutlak dalam kondisi apa pun.
- **SHOULD / SEBAIKNYA:** praktik sangat dianjurkan; deviasi wajib memiliki justifikasi teknis tertulis di ADR.
- **MAY / BOLEH:** pilihan opsional yang disesuaikan dengan konteks proyek.

## 0.3 Prinsip proporsionalitas & Anti-overengineering
Terapkan kontrol berdasarkan risiko nyata: klasifikasi data, dampak kegagalan, volume pengguna, dan kapasitas tim. **DILARANG** mengadopsi microservices, Kubernetes, service mesh, atau event-sourcing kompleks hanya karena tren. Pilih solusi terkecil dan paling sederhana yang memenuhi kebutuhan dan mengendalikan risiko.

## 0.4 Hierarchy of authority
Jika terjadi konflik instruksi:
1. Hukum, undang-undang, dan regulasi wajib yang berlaku.
2. Instruksi eksplisit Project Owner / Human Decision Maker.
3. Kebijakan keamanan, privasi, dan arsitektur spesifik proyek.
4. `AGENTS.md` proyek (inti + modul `.agents/rules/`) untuk **perilaku operasional agent**, dan dokumen ini (`SOFTWARE_ENGINEERING_PLAYBOOK_ver.claude.md`) untuk **standar mutu rekayasa**.
5. Preferensi, saran, atau asumsi AI Agent.
Agent **MUST** mengungkapkan konflik secara terbuka dan meminta keputusan eksplisit User, bukan memutuskan diam-diam.

**Pembagian peran `AGENTS.md` vs Playbook (ver.claude):**
- `AGENTS.md` menjawab *bagaimana agent bekerja* (izin, Git, push, sprint, delegasi, laporan). Untuk urusan ini `AGENTS.md` yang berlaku.
- Playbook menjawab *seperti apa software yang benar* (keamanan, data, API, pengujian, operasi). Untuk urusan ini playbook menjadi rujukan saat menyusun `ARCHITECTURE.md`, acceptance criteria, dan review.
- Bila keduanya bertentangan, **aturan yang lebih ketat berlaku sementara**, konflik dilaporkan, dan User memutuskan. Agent tidak memilih diam-diam aturan yang lebih longgar.
- Instruksi User boleh mengubah pilihan teknis, tetapi **tidak menurunkan guardrail keamanan secara diam-diam**: bila User meminta pengecualian (mis. melewati gerbang push), risikonya ditulis di `docs/SPRINT_LOG.md` atau ADR sebelum dijalankan. Hukum (poin 1) tidak dapat dikesampingkan oleh siapa pun.

## 0.5 Batas jaminan
Dokumentasi dan automated checks tidak menjamin sistem 100% bebas cacat. Seluruh kontrol wajib diverifikasi berbasis bukti riil (Git diff fisik, test output mentah, byte-level checks) dan dipantau di lingkungan operasional.

## 0.6 Cara agent memakai dokumen ini (progressive disclosure)
Dokumen ini panjang. Memuat seluruhnya di setiap sesi membuang konteks dan menurunkan kepatuhan agent pada aturan lain. Karena itu:
- Agent **TIDAK** membaca seluruh playbook di awal sesi. Yang wajib dibaca di awal sesi tetap `AGENTS.md` inti (lewat adapter platform bila perlu).
- Agent membaca **blok yang relevan** saat task menyentuh domainnya. Peta "jenis task → blok playbook" ada di modul `.agents/rules/standar-rekayasa.md` (Bagian 46) AgentForge.
- Task HIGH/CRITICAL, Specialist Security, dan Independent Reviewer membaca blok terkait **secara utuh**, bukan ringkasan.
- Di proyek target, salinan playbook disimpan di `docs/standards/` sebagai rujukan (bukan dokumen status, bukan sumber status task).

## 0.7 Umur panjang dokumen: dipakai di setiap proyek, diperbarui berkala
Playbook ini adalah **berkas mandiri** yang juga **dibawa utuh** oleh AgentForge ke setiap proyek. Supaya tetap benar bertahun-tahun:
- **Satu isi, banyak salinan:** berkas mandiri, salinan di root AgentForge, dan salinan di `docs/standards/` proyek harus identik per versi (cek `sha256`/`cmp`). Perubahan selalu dibuat di berkas mandiri lebih dulu, lalu disalin; versi dicatat di `CHANGELOG.md` AgentForge dan di `docs/PROJECT.md` proyek.
- **Nomor versi:** `MAYOR.MINOR` (v4.0, v4.1, ...). MINOR = koreksi/tambahan yang tidak mengubah aturan yang ada; MAYOR = aturan berubah atau dihapus. Setiap versi menambah baris di tabel perbandingan Part 2B, bukan menimpa sejarahnya.
- **Prinsip abadi vs fakta bertanggal:** prinsip (least privilege, evidence over claims, backup teruji, pemisahan peran) jarang berubah. Fakta yang bergantung waktu (versi standar, isi regulasi, fitur platform AI, parameter kriptografi) WAJIB diverifikasi ulang ke sumber resmi sebelum dipakai untuk keputusan penting, dan didaftar di tabel di bawah dengan tanggal cek terakhir.
- **Jadwal tinjau:** minimal tiap 6 bulan (lihat "Next mandatory review" di header), dan lebih cepat bila ada pemicu: rilis OWASP/NIST/WCAG baru, regulasi baru atau Lembaga PDP menerbitkan aturan teknis, insiden besar rantai pasok, atau perubahan besar platform AI yang dipakai.
- **Di proyek berjalan:** pembaruan playbook tidak otomatis menimpa keputusan proyek (AgentForge 1D). Proyek membandingkan tiap semester (modul `siklus-hidup-proyek.md` 50 D) dan menerapkan selektif atas ACC User.

**Daftar fakta bertanggal (tinjau ulang setiap jadwal tinjau):**
| Fakta | Nilai di v4.0 | Dicek terakhir | Sumber untuk dicek ulang |
|---|---|---|---|
| OWASP Top 10 web | 2025 | 2026-11-23 | owasp.org/Top10 |
| OWASP ASVS | 5.0.0 | 2026-11-23 | asvs.dev |
| OWASP LLM / Agentic Top 10 | 2025 / 2026 | 2026-11-23 | genai.owasp.org |
| NIST SP 800-63B | Rev. 4 (Agustus 2025) | 2026-11-23 | pages.nist.gov/800-63-4 |
| WCAG | 2.2 | 2026-11-23 | w3.org/TR/WCAG22 |
| SLSA | v1.2 | 2026-11-23 | slsa.dev |
| PCI DSS | v4.0.1 | 2026-11-23 | pcisecuritystandards.org |
| UU PDP / PP 33/2026 | berlaku penuh / berlaku 16 Jan 2027 | 2026-11-23 | jdih.setneg.go.id, peraturan.bpk.go.id |
| Parameter Argon2id / bcrypt / PBKDF2 | RFC 9106 opsi 2; bcrypt ≥12; PBKDF2 ≥600.000 | 2026-11-23 | OWASP Password Storage Cheat Sheet |
| Fitur Claude Code (CLAUDE.md, hooks, subagents, skills) | lihat Block AM | 2026-11-23 | code.claude.com/docs |

---

