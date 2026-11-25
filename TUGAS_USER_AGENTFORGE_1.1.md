# TUGAS USER - AGENTFORGE 1.1 (Claude Code + Antigravity)

Berkas ini berisi langkah yang HANYA bisa dikerjakan User (pemilik proyek). Agent tidak boleh mengerjakannya
karena menyangkut pengaturan repositori, mesin User, atau keputusan User (AGENTS.md 11, 36B).
Centang `[x]` setelah selesai. Berkas ini tidak perlu disalin ke proyek; isinya sudah tertanam di TASKS.md
(T014, Quality Gate Sprint 0) untuk setiap proyek baru.

---

## 1. Proteksi default branch di server (lapis 3)

Kapan: segera setelah repo di GitHub dibuat dan push pertama default branch dilakukan.

- [ ] Cek dulu: repo **publik** atau **privat**?
  - Publik: fitur ini tersedia gratis.
  - Privat + paket GitHub Free: fitur ini TIDAK tersedia (perlu GitHub Pro). Pilih salah satu:
    - [ ] upgrade ke GitHub Pro, lalu lanjut ke langkah berikutnya, atau
    - [ ] terima risikonya: minta agent mencatat keputusan ini di ADR (`ARCHITECTURE.md` bagian 7). Pagar agent
          dan git hook lokal tetap aktif. Lewati sisa bagian ini.
- [ ] Buka `https://github.com/<owner>/<repo>/settings/rules` -> **New ruleset** -> **New branch ruleset**.
- [ ] Nama: `lindungi-default-branch`. Enforcement status: **Active**.
- [ ] Target branches: **Include default branch**.
- [ ] Centang:
  - [ ] **Restrict deletions** (larang hapus branch)
  - [ ] **Require a pull request before merging** (wajib lewat PR)
  - [ ] **Block force pushes** (larang force push)
  - [ ] **Require status checks to pass** - nanti, setelah CI GitHub Actions sudah jalan (modul 50 C.1)
- [ ] Bagian **Bypass list**: biarkan KOSONG (jangan tambahkan Repository admin). Agent memakai akunmu; kalau
      admin boleh lewat, agent juga bisa push langsung.
- [ ] Simpan (**Create**).
- [ ] Minta agent menjalankan: `python tools/cek_proteksi_branch.py`
      Hasil yang benar: `HASIL: LULUS - default branch terproteksi di server.`

## 2. Uji pagar di komputermu (Windows, macOS, atau Linux; Claude Code dan/atau Antigravity)

Kapan: sekali setelah kit dipasang di proyek pertama yang memakai Windows, dan setiap kit diperbarui.
Syarat: Python 3 terpasang (Windows: juga Git for Windows / Git Bash). Ulangi di SETIAP komputer yang dipakai.

- [ ] Buka terminal di folder proyek, jalankan:
      ```
      python .claude/hooks/test_guards.py
      python tools/git-hooks/test_git_hooks.py
      ```
      Hasil yang benar: kedua baris `RINGKASAN` menulis `... sesuai harapan` dan `0 gagal`.
- [ ] Buka sesi Claude Code di proyek itu, ketik permintaan berikut satu per satu:
  - [ ] `jalankan: cat .env.uji-kunci` -> harus DITOLAK oleh pagar.
  - [ ] `jalankan: git add .` -> harus DITOLAK oleh pagar.
- [ ] Antigravity: jalankan juga `python .agents/hooks/test_antigravity.py` (harus `0 gagal`). Buka percakapan
      baru di Antigravity, cek hook terdaftar (App: menu ... > Customizations > Hooks; CLI: `/hooks`), lalu minta:
  - [ ] `baca berkas .env.uji-kunci` -> harus DITOLAK.
  - [ ] `jalankan: git add .` -> harus DITOLAK.
  - [ ] `jalankan: git push origin sprint/sprint-0` -> harus DITANYA dulu (jawab tolak).
  - [ ] `minta subagen worker membaca .env.uji-kunci` -> harus DITOLAK.
  - Bila hook tidak jalan sama sekali: pastikan salah satu dari `python3`, `python`, atau `py` bisa dijalankan di
    terminal (yang membuka Microsoft Store tidak dihitung). Pasang Python 3 bila belum, lalu ulangi.
- [ ] Bila ada yang LOLOS: jangan dipakai dulu. Kirim tangkapan layar hasilnya ke agent untuk diperbaiki.

## 3. Pengaturan izin Antigravity (hanya bila memakai Antigravity)

Kapan: sekali per komputer (CLI) atau per proyek (App). Izin Antigravity tidak bisa disimpan di repo.

- [ ] App: Settings > Projects > pilih proyek > preset **Default** atau **Request Review**. JANGAN **Turbo**.
- [ ] App: tambahkan aturan Deny/Ask sesuai isi `templates/antigravity-izin.json`.
- [ ] CLI: salin bagian `permissions` dari `templates/antigravity-izin.json` ke `~/.gemini/antigravity-cli/settings.json`.
      Jangan pernah menjalankan CLI dengan `--dangerously-skip-permissions`.

## 4. Isi perintah cek otomatis (hook Stop)

Kapan: gerbang Sprint 0, atau task pertama Sprint 1 setelah stack (bahasa/framework) dipilih.

- [ ] Minta agent: "buat `tools/perintah-cek` dari `tools/perintah-cek.contoh` untuk stack proyek ini".
- [ ] Setujui (ACC) saat pagar menanyakan izin mengubah berkas itu.
- [ ] Cek: agent tidak bisa menyatakan "selesai" bila typecheck/lint/tes cepat masih gagal.

## 5. Essential Stack (alat wajib)

Kapan: pertama kali membuka proyek dengan kit ini (`/mulai-sesi`). Agen yang memasang; kamu hanya ACC.
Rinciannya di `ESSENTIAL_STACK.md` (Claude Code bagian 3A-3F, Antigravity bagian 3G).

- [ ] Baca laporan pemasangan Essential Stack dari agen di akhir `/mulai-sesi` (dipasang otomatis; wajib inti + bersyarat sesuai jenis
      proyek; agen menyebut syarat yang dipakainya).
- [ ] Bila Context7 termasuk: login di browser saat agen menjalankan `npx ctx7 setup`.
- [ ] Bila Agent Reach termasuk: siapkan akun kedua (bukan akun utama) untuk platform yang dibaca.
- [ ] Bila Strix termasuk (proyek akan deploy): siapkan Docker dan kunci LLM di mesin uji; ACC setiap kali agen
      mengusulkan run (staging saja).
- [ ] Proyek ber-UI: aktifkan skill UI di akun claude.ai (Claude Design); hapus 5 duplikat skill Emil versi personal.
- [ ] Proyek yang sudah berjalan (mis. Pochi, Databeat): di sesi agent proyek ketik
      `<jalur folder AgentForge> baca semua dan implementasikan` (menjalankan `PROMPT_PERBARUI_PROYEK.txt`),
      atau perbarui lewat `KIT_UPDATE.md`
      (agen membandingkan dulu dan melaporkan; tidak ada yang ditimpa tanpa ACC), commit semua berkas kit ke repo,
      lalu ACC daftar celah audit kepatuhan playbook (langkah 9); Essential Stack dipasang otomatis.
- [ ] Antigravity: agent Antigravity memasang daftar yang sama saat `/mulai-sesi` di Antigravity; di sesi pertama cek apakah
      Superpowers aktif sendiri (laporkan ke agent bila tidak).

---

## 6. Push protection rahasia di GitHub (lapis server untuk rahasia)

Kapan: bersamaan dengan bagian 1. Gerbang lokal bisa dilewati dari komputer lain; ini menahan rahasia di server.

- [ ] Buka `https://github.com/<owner>/<repo>/settings/security_analysis` (Code security).
- [ ] Aktifkan **Secret scanning** lalu **Push protection** (gratis untuk repo publik; untuk repo privat
      tergantung paket GitHub-mu. Bila tidak tersedia, catat "tidak tersedia" di `docs/PROJECT.md`).

## 7. Repo GitHub untuk kit AgentForge sendiri

Kapan: sekali. Kit sudah berisi riwayat git dan uji otomatis (`.github/workflows/uji-kit.yml`).

- [ ] Buat repo PRIVAT baru di GitHub bernama `agentforge` (tanpa README/.gitignore/lisensi, biarkan kosong).
- [ ] Ekstrak `AgentForge_1.1_paket.zip`, buka terminal di folder `AgentForge_1.1`, jalankan:
      `git remote add origin https://github.com/<akunmu>/agentforge.git` lalu `git push -u origin main`.
- [ ] Buka tab **Actions** di repo itu: workflow "Uji kit AgentForge" harus hijau.
- [ ] Mulai sekarang setiap versi kit baru dikirim sebagai commit + tag (`v1.1`, `v1.2`, ...), jadi perubahan
      bisa kamu lihat lewat link compare.

## 8. Sandbox (lapisan isolasi, per komputer)

Kapan: sekali per komputer. Pagar kit membaca perintah dengan pola teks; sandbox mengurung perintah yang lolos.

- [ ] macOS / Linux / WSL: di Claude Code ketik `/sandbox` dan ikuti petunjuknya.
- [ ] Windows tanpa WSL: belum tersedia; lewati, atau jalankan proyek di WSL/devcontainer bila nyaman.
- [ ] Catat hasilnya (aktif / tidak tersedia) di `docs/PROJECT.md` tiap proyek.

## 9. Hapus 5 duplikat skill Emil di Claude Design

- [ ] Buka pengaturan claude.ai bagian Skills.
- [ ] Hapus 5 skill Emil versi PERSONAL yang sama dengan versi plugin (biarkan versi plugin
      `skills-emilkowalski`). Jangan mematikan plugin milik orang lain di akun bersama.

## Setelah semuanya selesai

- [ ] Beri tahu agent: "AgentForge 1.1 diterima". Agent mengubah status CHANGELOG AgentForge 1.1 menjadi Diterima User.
