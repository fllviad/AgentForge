# PWA dan rilis ke toko aplikasi

Dibaca dari folder kit acuan, hanya bila `Bentuk produk:` berisi PWA atau Aplikasi toko; tidak disalin ke proyek.
Tambahan atas modul siklus-hidup-proyek 50 B2.

**Angka, biaya, dan syarat di bawah dicek 29 Des 2026 dan sering berubah. Cek ulang sebelum dipakai.**
Yang "belum pasti" jangan ditebak. Bukan nasihat hukum.

## 1. Pilih bentuk

| Bentuk | Cocok bila | Konsekuensi |
|---|---|---|
| Web saja | Dipakai sesekali lewat tautan | Paling murah |
| PWA | Ingin ikon di layar utama atau tahan sinyal buruk | Web + manifest + uji di ponsel; tanpa tinjauan toko |
| Web dibungkus ke toko | Pengguna mencari di toko | Akun, tinjauan, aturan bayar toko; iOS bisa ditolak (bagian 4) |
| Native atau lintas platform | Butuh fitur perangkat yang dalam | Kode dan perawatan terpisah dari web |

Rekomendasi: mulai dari PWA; ke toko hanya bila alasannya jelas. Android dulu (TWA), iOS belakangan.

## 2. PWA

- HTTPS dan manifest: `name`/`short_name`, `start_url`, `display` (mis. `standalone`), ikon 192 dan 512 px,
  `prefer_related_applications` kosong atau `false` [P1]. Service worker bukan syarat pasang, hanya perlu untuk luring dan notifikasi [P1].
- Android (Chrome): ajakan pasang muncul sesudah syarat di atas dan ada interaksi pengguna [P2].
- iPhone/iPad: dipasang manual lewat menu Bagikan, "Tambah ke Layar Utama" [P1]; tulis petunjuknya di aplikasi.
  Sejak iOS 26 situs yang ditambahkan terbuka sebagai web app kecuali pengguna mematikannya [P3].
- Notifikasi iOS: 16.4 ke atas, sudah dipasang di layar utama, dan izin diminta sesudah pengguna menekan sesuatu [P4].
- Penyimpanan bisa dihapus peramban [P5], [P6]. Data penting disimpan di server; perangkat hanya salinan.

Luring yang aman:
- Cache berkas statis saja. Jawaban API berisi data pengguna tidak di-cache, kecuali dipisah per akun dan dihapus saat keluar.
- Keluar akun menghapus cache dan IndexedDB. Antrean kiriman yang belum kosong dikirim dulu; bila gagal, peringatkan dan minta konfirmasi
  sebelum dihapus. Sesi kedaluwarsa: antrean ditahan untuk pemiliknya, tidak dikirim atau ditampilkan ke akun lain.
- Tes: masuk A, keluar, masuk B, matikan jaringan; data A tidak boleh muncul. Ulangi dengan sesi A yang kedaluwarsa dan antrean terisi.
- Kiriman yang belum sampai server jangan ditulis "tersimpan". Tangani kiriman ganda dan bentrok.
- Service worker harus bisa diperbarui: versi baru menunggu sampai semua tab lama ditutup [P7]. Beri tombol "Muat versi baru",
  hapus cache lama saat aktivasi, dan siapkan cara mencabut service worker yang rusak. Uji pembaruan dari versi lama.

Uji di ponsel asli, minimal satu Android dan satu iPhone: pasang, buka dari ikon, mode pesawat, perbarui versi, masuk dan keluar.
Emulator tidak cukup.

## 3. Google Play

- Akun: US$25 sekali bayar, usia minimal 18, verifikasi identitas; akun pribadi juga memverifikasi punya perangkat Android [G1].
- Akun organisasi butuh nomor D-U-N-S (gratis, bisa sekitar 30 hari) [G2], [A0]. Aplikasi keuangan, kesehatan, VPN, atau pemerintah
  wajib akun organisasi [G15].
- **Akun pribadi yang dibuat sesudah 13 Nov 2023:** uji tertutup dengan minimal 12 penguji, ikut 14 hari berturut-turut, sebelum boleh
  mengajukan produksi [G3]. Cari penguji sejak awal.
- Verifikasi pengembang Android: mulai 30 Sep 2026 berlaku di Indonesia untuk toko peserta, meluas global 2027 [G4].
  APK di luar Play ikut terkena nantinya; akun distribusi terbatas gratis sampai 50 perangkat [G5].
- Target API: aplikasi baru dan pembaruan wajib Android 16 (API 36) sejak 31 Agu 2026 [G6]. Angka 2027: belum pasti.
- Format: Android App Bundle (`.aab`) untuk aplikasi baru [G7]. Play App Signing: Google memegang kunci aplikasi, Anda memegang kunci
  unggah, yang bisa diminta reset bila hilang [G8].
- TWA (membungkus PWA milik sendiri, mis. dengan Bubblewrap) [T1]: `https://domain/.well-known/assetlinks.json`, tipe `application/json`,
  tanpa redirect [T2]. Isi sidik jari SHA-256 **kunci aplikasi dari Play Console**, bukan hanya kunci di laptop [T3].
  Bila salah, bilah alamat peramban tetap tampil.
- Formulir Keamanan Data dan tautan kebijakan privasi wajib, juga bila tidak mengumpulkan data (kecuali hanya jalur uji internal).
  Data dari SDK pihak ketiga ikut dilaporkan [G9].
- Ada pembuatan akun: sediakan hapus akun di aplikasi **dan** tautan web untuk memintanya [G10].
- Barang atau fitur digital: umumnya wajib Google Play Billing; barang dan jasa fisik tidak [G11]. Indonesia masuk program pilihan
  pembayaran lain untuk aplikasi non-game, dengan syarat pendaftaran [G12]. Tarif baru untuk Indonesia: belum pasti [G13].
- Webview situs milik orang lain tanpa izin dilarang [G14].

## 4. App Store (iOS)

- Akun: US$99 per tahun; autentikasi dua faktor dan nama legal. Organisasi: badan hukum, D-U-N-S, situs sendiri [A0].
- Perlu Mac untuk Xcode [A1]. Unggahan sejak 28 Apr 2026: Xcode 26 dan SDK iOS 26 atau lebih baru [A2]. Syarat 2027: belum pasti.
- **Pembungkus web tipis ditolak** (pedoman 4.2): harus ada fitur, isi, dan tampilan yang lebih dari situs yang dikemas ulang [A3].
  Bila tidak ada tambahan nyata, berhenti di PWA.
- Label privasi dan URL kebijakan privasi wajib, termasuk data pihak ketiga [A4].
- Ada pembuatan akun: hapus akun harus bisa di dalam aplikasi (5.1.1(v)) [A3].
- Login pihak ketiga (mis. Google) sebagai akun utama: sediakan juga pilihan login yang menjaga privasi (4.8, ada pengecualian) [A3].
- Barang atau fitur digital: wajib In-App Purchase (3.1.1). Barang dan jasa fisik justru dilarang memakainya (3.1.3(e)).
  Di toko Indonesia tidak boleh mengarahkan ke pembayaran luar; pengecualian hanya untuk etalase atau jenis aplikasi tertentu [A3].
- Peninjau butuh akun demo yang berfungsi dan server menyala (2.1) [A3].
- Uji lewat TestFlight: penguji luar butuh tinjauan build pertama [A5]; build berlaku 90 hari [A6].

## 5. Bagian User dan yang butuh ACC

User sendiri: membuat akun, verifikasi identitas, membayar, menyetujui perjanjian, mencari penguji, menekan tombol kirim.
Agent: kode, manifest, ikon, draf teks toko, dan isian privasi sesuai perilaku kode; tidak mengarang klaim.

- Akun berbayar dan layanan build berbayar: ACC (AGENTS.md 11 butir 5).
- Kunci penandatanganan, sertifikat, dan kunci API toko = rahasia (19C): di luar repo, punya cadangan terenkripsi, tidak ditempel ke chat.
  `*.keystore`, `*.jks`, `*.p12` sudah dijaga; tambahkan `*.p8`, `*.mobileprovision`, `key.properties`, dan `keystore.properties` ke
  `tools/daftar_rahasia_proyek.py`. Kunci JSON akun layanan Play diberi nama `service-account-<proyek>.json` supaya ikut terjaga.
- Mengunggah atau merilis ke toko = deploy: ACC setiap kali.

## 6. Jebakan

- Menjanjikan tanggal rilis sebelum verifikasi akun dan uji 14 hari selesai.
- Nama paket dan Bundle ID sulit diganti sesudah terbit; pakai domain sendiri.
- Fitur digital di aplikasi toko dijual lewat pembayaran web.
- Isian privasi tidak cocok dengan SDK terpasang; akun atas nama pembuat bayaran, bukan pemilik produk.

## 7. Perawatan tahunan (masukkan kalender 50 D)

- Bayar Apple. Jaga verifikasi dan data kontak kedua akun.
- Cek target API Play (biasanya berubah sekitar Agustus) dan syarat Xcode/SDK Apple [G6], [A2].
- Cek ulang formulir privasi, kebijakan bayar, sertifikat kedaluwarsa, dan cadangan kunci; uji di OS ponsel terbaru.

<!-- Sumber resmi, dibuka 29 Des 2026 -->

[P1]: https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps/Guides/Making_PWAs_installable
[P2]: https://web.dev/articles/install-criteria
[P3]: https://webkit.org/blog/17333/webkit-features-in-safari-26-0/
[P4]: https://webkit.org/blog/13878/web-push-for-web-apps-on-ios-and-ipados/
[P5]: https://webkit.org/blog/14403/updates-to-storage-policy/
[P6]: https://webkit.org/blog/10218/full-third-party-cookie-blocking-and-more/
[P7]: https://web.dev/articles/service-worker-lifecycle
[G1]: https://support.google.com/googleplay/android-developer/answer/6112435
[G2]: https://support.google.com/googleplay/android-developer/answer/13628312
[G3]: https://support.google.com/googleplay/android-developer/answer/14151465
[G4]: https://developer.android.com/developer-verification
[G5]: https://developer.android.com/developer-verification/guides/faq
[G6]: https://support.google.com/googleplay/android-developer/answer/11926878
[G7]: https://developer.android.com/guide/app-bundle
[G8]: https://support.google.com/googleplay/android-developer/answer/9842756
[G9]: https://support.google.com/googleplay/android-developer/answer/10787469
[G10]: https://support.google.com/googleplay/android-developer/answer/13327111
[G11]: https://support.google.com/googleplay/android-developer/answer/9858738
[G12]: https://support.google.com/googleplay/android-developer/answer/13821247
[G13]: https://support.google.com/googleplay/android-developer/answer/16954621
[G14]: https://support.google.com/googleplay/android-developer/answer/9899034
[G15]: https://support.google.com/googleplay/android-developer/answer/13634885
[T1]: https://developer.chrome.com/docs/android/trusted-web-activity
[T2]: https://developer.android.com/training/app-links/configure-assetlinks
[T3]: https://developer.chrome.com/docs/android/trusted-web-activity/android-for-web-devs
[A0]: https://developer.apple.com/programs/enroll/
[A1]: https://developer.apple.com/support/xcode/
[A2]: https://developer.apple.com/news/upcoming-requirements/
[A3]: https://developer.apple.com/app-store/review/guidelines/
[A4]: https://developer.apple.com/app-store/app-privacy-details/
[A5]: https://developer.apple.com/testflight/
[A6]: https://developer.apple.com/help/app-store-connect/test-a-beta-version/testflight-overview
