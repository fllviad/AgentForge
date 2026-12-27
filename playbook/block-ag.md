<!-- Pecahan playbook. Master utuh disimpan User di luar kit; jangan diedit di sini, buat ulang lewat tools/pecah_playbook.py --sumber <master>. -->

# BLOCK AG — END-TO-END QUALITY GATES & SPRINT CHECKPOINTS

## AG.1 Sprint 0 Foundation gate
- [ ] `README.md` (Navigator) memuat status aktif dan Sprint Calendar lengkap hingga Go Live.
- [ ] `PRD.md`, `APP_FLOW.md`, `DESIGN_SYSTEM.md`, dan `ARCHITECTURE.md` terisi lengkap dan disetujui.
- [ ] Repositori terinisialisasi bersih dengan `.gitignore`, `.gitattributes`, dan `.env.example`.
- [ ] Dilarang ada kode aplikasi produksi yang ditulis di Sprint 0.

## AG.2 Implementation gate
- [ ] Kode mematuhi standar arsitektur dan konvensi proyek.
- [ ] Input divalidasi dan otorisasi ditegakkan di sisi server.
- [ ] Staging Git menggunakan pathspec spesifik (bebas file sampah).
- [ ] Tidak ada credential yang di-hardcode.

## AG.3 Verification & Review gate
- [ ] Seluruh unit dan integration tests relevan berstatus HIJAU (PASS).
- [ ] Independent Reviewer (read-only pada sesi terpisah) telah memeriksa diff dan menyetujui.
- [ ] Verifikasi visual headless (bila menyentuh UI) mematuhi aturan isolasi browser dan viewport.

## AG.4 Pre-push gate (9 gerbang kata "push")
*Koreksi ver.claude:* v3.5 menyebut "8 aturan" tetapi hanya mencantumkan 5 gerbang (cakupan diff, regresi, dan default branch remote terlewat), dan gerbang merge-tree menunjuk "cabang basis". Daftar di bawah disamakan dengan AgentForge 36B butir 2 (sumber tunggal).
- [ ] Pemicu: User secara eksplisit mengetik atau memerintahkan kata "push" (bukan gerbang teknis, tetapi syarat mutlak).
- [ ] G1 Cabang yang di-push adalah Sprint Branch / release branch, bukan default branch.
- [ ] G2 Cakupan berkas dan `git diff` bersih dari berkas sampah/sementara.
- [ ] G3 Regresi yang relevan hijau pada pohon yang persis akan di-push (exit code dibaca dari berkas).
- [ ] G4 Pemindaian rahasia pada diff bersih (`.env`, kunci API, token, URL webhook, ID chat, DSN, sandi).
- [ ] G5 Akhir baris CR/LF sesuai `.gitattributes`, dihitung per byte dengan alat deterministik.
- [ ] G6 Berkas .md proyek sinkron; bukti `git grep` kalimat usang + SHA komit dokumen. Yang menahan push hanya kalimat usang yang bisa menyesatkan tindakan; sisanya jadi task.
- [ ] G7 `git merge-tree` terhadap **default branch** bersih tanpa konflik.
- [ ] G8 Default branch ada di remote dan sesuai catatan `docs/PROJECT.md`.
- [ ] G9 Review AI atas seluruh diff cabang oleh reviewer independen baru, tanpa temuan yang menghalangi.
- [ ] Setelah push: log PR HTML dibuat, tautan dibuka di browser User, judul + deskripsi PR disebut di chat beserta tautannya.

## AG.5 Release & Operations gate
- [ ] Artifact build terverifikasi; ditandatangani (SLSA v1.2 / Cosign) bila artefaknya dibagikan ke pihak lain.
- [ ] Database migration backward-compatible dan di-backup.
- [ ] Observability dan structured logging aktif; error budget alerting bila proyek punya SLO.
- [ ] Runbook operasional tersedia dan prosedur rollback teruji.

---

