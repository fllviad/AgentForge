# CARA PAKAI AGENTFORGE (contekan satu halaman untuk User)

## Kalimat yang kamu ketik

| Situasi | Ketik di sesi agent | Yang terjadi |
|---|---|---|
| Proyek BARU | tempel isi `PROMPT_PROYEK_BARU.txt` + ide proyek | Agent menyusun dokumen Sprint 0, memasang kit dan alat wajib. Pakai model Opus |
| Proyek BERJALAN, kit ada versi baru | `<jalur folder AgentForge> baca semua dan implementasikan` | Agent menarik versi kit terbaru (folder kit = hasil clone repo AgentForge), membaca semua berkas kit, membandingkan, menerapkan, memasang alat wajib, merekomendasikan alat dari RESOURCES, dan mengaudit playbook. Pakai model Opus |
| Rilis kit baru dari Claude (bundle) | tempel blok rilis yang diberikan Claude ke agent proyek yang memegang repo kit, lalu `push` | Agent menaruh cabang `rilis/<versi>` di repo AgentForge dan membuka tautan PR; kamu Create PR lalu Merge (pilih "Create a merge commit") |
| Mulai/lanjut kerja harian | `/mulai-sesi` | Agent membaca HANDOVER, TASKS, cek alat, lalu melanjutkan task |
| Selesai sesi | `/tutup-sesi` | Agent menulis HANDOVER dan session log |
| Siap kirim ke GitHub | `push` | Agent menjalankan gerbang push G1-G8, push cabang sprint, lalu membuka tautan PR di peramban |
| Kembali dari platform lain | `/audit-kembali` | Agent mengaudit pekerjaan platform pengganti |

## Kapan kamu perlu bertindak (ACC)

Hanya untuk: push, migrasi/ubah data penting, deploy/server, rahasia (`.env`, kunci), perintah `ssh`/`scp`,
mengubah pagar/aturan agent, alat baru di luar daftar wajib, ganti stack/library inti atau upgrade mayor.
Selain itu agent memutuskan sendiri dan melapor (termasuk memasang library di folder proyek).

## Yang kamu kerjakan sendiri (agent tidak bisa)

- Klik "Create pull request" lalu "Merge pull request" di GitHub setelah push (proyek dan repo kit).
- Memasang skill UI di Claude Design (Anti-Slop, ui-ux-pro-max, Emil, Modern Web Guidance, Avoid AI Writing).
- Login sekali bila diminta (mis. Context7), menyiapkan akun kedua untuk Agent Reach.
- Memilih model sesi (`/model`): Opus untuk setup proyek/pembaruan kit dan kerja keamanan; selain itu Sonnet cukup.

## Cara membaca laporan agent

Setiap laporan diawali `UNTUK USER`: ringkasan 3-5 baris, lalu "Butuh ACC: ya/tidak". Bila "tidak", tidak perlu
membalas. Bila "ya", balas "acc" atau koreksi.

## Bila ada yang aneh

- Agent minta ACC untuk hal di luar daftar di atas: tegur, minta ia mengikuti `AGENTS.md` bagian 11.
- Agent berhenti menunggu padahal tidak ada ACC: ketik "lanjut".
- Konteks penuh/lambat: biarkan agent memperbarui HANDOVER, lalu `/clear` dan `/mulai-sesi`.
