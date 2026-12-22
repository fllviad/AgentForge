<!-- Pecahan playbook. Master utuh disimpan User di luar kit; jangan diedit di sini, buat ulang lewat tools/pecah_playbook.py --sumber <master>. -->

# BLOCK O — TESTING PYRAMID, QA, ISOLATED DATA & EVIDENCE-BASED GATES

## O.1 Testing pyramid
- **Unit Tests (Dasar Piramida - Cepat & Banyak):** fungsi murni, kalkulasi, business rules terisolasi tanpa I/O.
- **Integration Tests (Tengah - Moderat):** interaksi antar modul, repository ke database nyata (Testcontainers), middleware handler.
- **API & Contract Tests:** memverifikasi kepatuhan terhadap skema OpenAPI dan validasi boundary payload.
- **End-to-End (E2E) Tests (Puncak - Kritis & Selektif):** alur perjalanan kritis pengguna (pendaftaran, login, checkout pembayaran) menggunakan Playwright/Cypress sebagai library tes di proyek (Playwright MCP untuk browsing tidak dipakai; membaca web memakai Agent Reach, lihat `ESSENTIAL_STACK.md`).
- **Security & Regression Tests:** pengujian regresi otomatis terhadap kerentanan yang pernah ditemukan.

## O.2 Test data management
- DILARANG menggunakan data pribadi riil atau database backup produksi sebagai data testing.
- Gunakan data sintetis atau data yang dianonimkan menyeluruh.
- Setiap test suite harus mampu menyiapkan datanya sendiri (*isolated seed*) dan membersihkannya kembali setelah selesai (*tear down*).

## O.3 Evidence-based quality gates
Task atau PR hanya boleh disetujui jika seluruh check lolos: Lint/Formatting 100% lulus, Type Check bersih tanpa type bypass (`any`), test suite berstatus HIJAU, tidak ada secrets bocor, dan dilaporkan dengan bukti mentah (raw execution logs).

## O.4 Disiplin tes tambahan (BARU ver.claude)
- **Kode keluar dibaca dari berkas, bukan dari pipa:** `tee`/`tail` dapat menyembunyikan kode keluar test runner. Simpan keluaran ke berkas dan catat exit code terpisah (selaras `AGENTS.md` 23B butir 1).
- **Tes flaky:** tes yang kadang merah kadang hijau tidak boleh di-retry diam-diam sampai hijau. Karantina dengan label, catat sebagai task `[DEBT]`, dan perbaiki penyebabnya.
- **Property-based testing** untuk logika hitung (gaji, pajak, diskon, stok, pembulatan): uji sifat yang harus selalu benar (mis. total = jumlah rincian, tidak ada saldo negatif) dengan banyak input acak.
- **Tes yang ditulis agent wajib bisa gagal:** setiap tes baru dibuktikan merah dulu pada kode lama atau kode yang sengaja dirusak (merah-lalu-hijau, `AGENTS.md` 23B butir 6). Tes yang selalu hijau tanpa bisa merah adalah tes palsu.
- **Dilarang melemahkan tes demi hijau** (AJ 22) termasuk: menghapus assertion, menambah `skip`, memperlebar toleransi angka, atau merekam ulang golden tanpa bukti.
- **Dilarang melonggarkan konfigurasi linter, type checker, atau tes supaya lulus.** Bila memang perlu diubah, jelaskan alasannya di laporan.

---

