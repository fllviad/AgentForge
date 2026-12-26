# Struktur folder kode aplikasi per jenis proyek

Dipakai saat Sprint 0 (task T017), sesudah teknologi di `ARCHITECTURE.md` diputuskan. Agent memilih SATU pohon yang cocok, lalu menulisnya
di `docs/CODE.md` bagian 2. Foldernya baru dibuat oleh task kode pertama, karena Sprint 0 tidak berisi kode. Berkas ini
dibaca dari folder kit acuan dan tidak disalin ke proyek. Diperiksa terakhir: 27 Desember 2026; bila dokumentasi resmi kerangka berbeda,
dokumentasi resmi yang diikuti.

## Aturan umum

1. Bawaan kerangka menang. `src/` + `tests/` di akar hanya untuk teknologi yang tidak punya kebiasaan sendiri.
2. Folder dibuat saat ada isinya. Tidak ada folder kosong "untuk nanti".
3. Berkas pintu masuk (rute, perintah, halaman) tipis. Aturan bisnis ada di folder logika, sehingga bisa dites tanpa kerangka (playbook AR.2).
4. Mulai per jenis berkas. Pindah ke per fitur (`features/<nama>/`) bila satu folder berisi lebih dari sekitar 10 berkas dari 3 topik atau lebih,
   atau satu perubahan selalu menyentuh 3 folder. Pindahkan satu fitur per task.
5. Nama folder menyebut isinya. Hindari `utils`, `helpers`, `common`, dan `misc`: isinya cepat bercampur.
6. Sarang folder paling dalam 3-4 tingkat di bawah folder kode.
7. Nama berkas tes menyebut perilaku atau area yang dites. Kode task cukup di pesan komit.
8. Satu sumber skema database dan satu folder migrasi yang berurutan. Migrasi yang sudah dijalankan tidak diedit; buat yang baru.
9. Berkas kode yang melewati sekitar 1.500 baris ditandai "terlalu besar" di `docs/CODE.md` bagian 2. Logika baru masuk berkas lain.
10. Struktur hanya ditulis di `docs/CODE.md` bagian 2. Dokumen lain cukup menautkannya.

## Folder yang sudah punya arti

| Folder | Dipakai untuk |
|---|---|
| `tools/` | Milik kit. Skrip aplikasi masuk `scripts/` |
| `docs/` | Dokumen proyek. Jangan dijadikan sumber GitHub Pages karena dokumen internal ikut terbit |
| `public/` | Berkas yang disajikan apa adanya. Apa pun di sini bisa dibuka siapa saja |
| `tests/fixtures/` | Data contoh untuk tes, tanpa data asli |

Tidak pernah masuk repo: berkas rahasia (AGENTS.md 19C), paket terpasang (`node_modules/`, `vendor/`, `.venv/`), hasil build, log, unggahan
pengguna, dan salinan database. Lockfile selalu masuk repo.

## Membuat proyek dengan generator

Generator seperti `create-vite`, `create-next-app`, dan `laravel new` bisa menolak folder yang sudah berisi, atau MENGHAPUS isinya, termasuk
berkas kit.

1. Jalankan generator di folder sementara yang kosong, di luar repo.
2. Salin hasilnya ke repo tanpa menimpa berkas yang sudah ada.
3. Gabungkan `.gitignore` dan `README.md` dengan tangan. `AGENTS.md` dan `CLAUDE.md` buatan generator tidak disalin.
4. Jangan memakai `--overwrite`, `--force`, atau pilihan "hapus berkas yang ada". Untuk Next.js tambahkan `--no-agents-md`.
5. Periksa `git status`: tidak boleh ada berkas kit yang berubah atau terhapus.

## Pohon per jenis

Tanda `*` = letaknya ditentukan kerangka, jangan dipindah. Yang lain boleh disesuaikan.

### Next.js (App Router)

```
src/app/ *          rute saja: page.tsx, layout.tsx, route.ts
src/components/     tampilan yang dipakai beberapa halaman
src/lib/<area>/     aturan bisnis dan akses data
public/ *           gambar dan berkas statis
tests/              tes alur penuh; tes unit di samping kode atau di tests/<area>/ (pilih satu)
```

`app/`, `components/`, dan `lib/` langsung di akar tanpa `src/` juga sah. Pilih satu di awal.

### Vite + React (aplikasi web atau PWA)

```
index.html *        pintu masuk, di akar
src/main.tsx        titik mulai
src/components/     tampilan bersama
src/lib/<area>/     aturan bisnis; satu berkas menjadi satu-satunya pemanggil backend
src/assets/         gambar yang di-import kode
public/             ikon, manifest, robots.txt
tests/e2e/          tes alur penuh; tes unit di samping kode (nama.test.ts)
```

### Astro (situs konten)

```
src/pages/ *             satu berkas = satu halaman
src/content.config.ts *  bentuk data tulisan
src/content/             isi tulisan
src/layouts/, src/components/, src/styles/
public/ *                font, robots.txt
```

### Python: API atau web (FastAPI)

```
app/main.py         membuat aplikasi
app/routers/        rute per topik
app/services/       aturan bisnis
app/db/             akses data
migrations/         perubahan database berurutan (Alembic: alembic/versions/)
tests/              mengikuti susunan app/
```

Proses latar (penjadwal, pengambil data) yang dideploy terpisah mendapat folder sendiri di akar, mis. `worker/`.

### Python: paket atau alat baris perintah

```
src/<nama_paket>/   kode, termasuk cli.py
tests/
```

### Laravel

```
app/ *  bootstrap/ *  config/ *  database/ *  public/ *  resources/ *  routes/ *  storage/ *
app/Services/       aturan bisnis, bila controller mulai panjang
tests/Feature/, tests/Unit/
```

Jangan menambah `src/`. Migrasi di `database/migrations/`, data contoh di `database/seeders/`.

### Tauri (aplikasi desktop)

```
src/                      tampilan, ikuti pohon Vite
src-tauri/ *              bagian Rust
src-tauri/src/lib.rs      pendaftaran perintah; main.rs tidak diubah
src-tauri/src/<area>.rs   aturan bisnis per area
src-tauri/src/db/         akses data dan migrasi, dipecah per area
src-tauri/capabilities/ * izin yang boleh dipakai tampilan
e2e/                      tes alur penuh
```

### Expo (aplikasi HP)

```
src/app/ *          rute dan _layout SAJA; komponen dan tes di sini dianggap rute
src/components/, src/hooks/, src/lib/<area>/
```

### Supabase (tambahan untuk pohon mana pun)

```
supabase/config.toml *
supabase/migrations/ *    semua perubahan database lewat sini
supabase/functions/ *     satu folder per fungsi; kode bersama di _shared/
supabase/seed.sql         data contoh saja
supabase/tests/database/  tes aturan akses data
```

### Tampilan dan server dalam satu repo

```
frontend/           proyek lengkap, ikuti pohonnya sendiri
backend/            proyek lengkap, ikuti pohonnya sendiri
```

Ini bawaannya. `apps/` + `packages/` hanya bila ada 2 aplikasi atau lebih yang benar-benar berbagi kode TypeScript.

### Jenis lain

Ikuti dokumentasi resmi kerangkanya. Bila tidak ada kebiasaan yang jelas: `src/<area>/` dan `tests/<area>/`.

## Proyek yang sudah berjalan

Struktur lama TIDAK dirombak: memindahkan folder bisa merusak impor, tes, dan deploy tanpa manfaat bagi pengguna.

1. Cocokkan `docs/CODE.md` bagian 2 dengan folder yang nyata.
2. Ganti pohon folder yang usang di dokumen lain dengan tautan ke sana.
3. Aturan umum berlaku untuk berkas baru. Folder lama dipindah hanya lewat task sendiri yang diminta User.
