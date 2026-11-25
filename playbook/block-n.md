<!-- Pecahan playbook. Master utuh disimpan User di luar kit; jangan diedit di sini, buat ulang lewat tools/pecah_playbook.py --sumber <master>. -->

# BLOCK N — CI/CD, SLSA v1.2, SBOM & THIRD-PARTY MCP/TOOL PROVENANCE

## N.1 Modern CI/CD pipeline
Pipeline terstandarisasi: (1) Checkout deterministik -> (2) Dependency resolution via lockfile -> (3) Linting & Type check (`tsc --noEmit`) -> (4) Automated unit & integration tests -> (5) Security scanning (SAST, SCA, Secret scan) -> (6) Reproducible build -> (7) Artifact signing (Sigstore Cosign) -> (8) Staged deployment ke Staging -> Smoke tests -> Production rollout.

## N.2 Supply-chain security (SLSA v1.2 & SBOM)
- Generate SBOM dalam format CycloneDX atau SPDX pada setiap rilis untuk menginventarisasi seluruh komponen.
- Kepatuhan **SLSA v1.2 (Nov 2025):** menerapkan Source Track di samping Build Track untuk memastikan provenance source code dan artifact build tidak dapat dipalsukan.
- **Penanganan Komponen Pihak Ketiga & MCP/Skills/Plugin (AgentForge Standard):**
  - Seluruh script, skills, rules, server MCP, plugin, dan paket komunitas yang diunduh dari luar repositori dianggap **TIDAK TEPERCAYA** (*Untrusted Third-Party*).
  - DILARANG mengunduh atau memasang alat pihak ketiga secara otomatis tanpa persetujuan eksplisit User.
  - Setiap instalasi alat pihak ketiga WAJIB disertai audit keamanan, pematokan versi/commit permanen (*pinned version*), dan pencatatan berkas `ASAL-PEMASANGAN.txt` di direktori alat tersebut (memuat sumber, tanggal, versi, tujuan, dan bukti persetujuan User).
- **Proteksi Dependency Confusion & Typosquatting:** gunakan scope package resmi (`@mycompany/pkg`), konfigurasikan registry privat secara benar, dan verifikasi hash integritas lockfile.

## N.3 Rantai pasok di era agent coding (BARU ver.claude)
- **Slopsquatting (nama paket halusinasi AI):** model kadang menyarankan paket yang tidak ada, lalu penyerang mendaftarkan nama itu berisi malware. Sebelum mengusulkan dependensi baru, agent WAJIB memverifikasi di registry resmi: paket ada, nama persis (bukan mirip), penerbit/organisasi, umur rilis pertama, jumlah unduhan/pemakai, repositori sumber, lisensi, dan advisory keamanan. Paket berumur sangat muda atau tanpa repositori sumber = tandai merah dan laporkan. Hasil verifikasi ikut dalam usulan dependensi (`AGENTS.md` bagian 14).
- **Instalasi deterministik:** pakai perintah instal berbasis lockfile (`npm ci`, `pnpm install --frozen-lockfile`, `pip install --require-hashes`/`uv sync --locked`). Lockfile wajib di-commit dan perubahan lockfile ikut di-review.
- **Skrip instalasi:** paket npm dapat menjalankan skrip `postinstall`. Untuk paket yang belum dipercaya, instal dengan `--ignore-scripts` di lingkungan terisolasi dulu, periksa, baru izinkan.
- **GitHub Actions / CI pihak ketiga:** pin setiap action ke **SHA commit penuh** (bukan tag `@v4` yang bisa dipindah), set `permissions:` minimum di workflow (default `contents: read`), dan jangan memberi secret ke workflow yang dipicu `pull_request_target` dari fork.
- **Pembaruan dependensi:** gunakan Dependabot/Renovate dengan masa tunggu (mis. rilis harus berumur ≥ 3–7 hari sebelum diambil) untuk mengurangi risiko rilis berbahaya yang baru dipublikasikan; upgrade mayor tetap butuh ACC User.
- **AIBOM:** untuk aplikasi yang memakai model/agent, inventaris juga model (nama + versi), server MCP, dan tool yang dipanggil, bukan hanya paket kode.

---

