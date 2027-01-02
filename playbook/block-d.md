<!-- Pecahan playbook. Master utuh disimpan User di luar kit; jangan diedit di sini, buat ulang lewat tools/pecah_playbook.py --sumber <master>. -->

# BLOCK D — UI/UX, FRONTEND, ACCESSIBILITY (WCAG 2.2 AA) & HEADLESS VERIFICATION

## D.1 Pengertian
Frontend engineering membangun antarmuka pengguna, interaksi, manajemen state, perutean, performa client-side, dan keamanan browser.

## D.2 Frontend architecture
Struktur modular per framework: Routes/Pages, Components (atomik/molekul), State Management (isolasi state lokal, server cache, dan global state), API Clients, Schemas/Types (Zod/TypeScript), Styles, dan Design Tokens.

## D.3 Aturan styling UI: Badges & Pills (aturan merek proyek)
Gaya badge, pill, dan indikator teks berwarna ditetapkan `DESIGN_SYSTEM.md` proyek, bukan kit. Contoh aturan merek yang dipakai sebagian proyek: tanpa warna latar sama sekali, hanya teks atau ikon yang diwarnai, border tipis bila `DESIGN_SYSTEM.md` menetapkannya. Bila `DESIGN_SYSTEM.md` proyek memuat aturan seperti itu, ia berlaku seketat aturan kit di proyek tersebut; bila tidak, ikuti token dan komponen yang ditetapkan `DESIGN_SYSTEM.md`.

*Catatan AgentForge 1.5.0:* aturan "tanpa background" dulu tertulis di `AGENTS.md` bagian 22 sebagai standar kit. Aturan itu berasal dari satu proyek, jadi dipindah ke `DESIGN_SYSTEM.md` proyek yang memakainya (modul `ui-desain-dan-visual.md` bagian 22).

*Aturan ikon (preferensi User):* emoji/emotikon DILARANG di UI, mockup, dan keluaran agent. Ikon hanya diambil dari library ikon yang ditetapkan `DESIGN_SYSTEM.md` (mis. Lucide, Heroicons, Material Symbols), dengan label teks atau `aria-label` untuk aksesibilitas.

## D.4 Protokol verifikasi visual headless (AgentForge Standard)
Dalam verifikasi visual atau pengambilan screenshot otomatis oleh AI Agent:
1. **Pembungkus Browser Terisolasi:** Setiap pemanggilan browser headless (Chrome) WAJIB menggunakan wrapper script dengan flag keamanan wajib: `--headless=new`, `--user-data-dir` unik sekali pakai (temporary profile), `--no-first-run`, `--no-default-browser-check`, `--disable-extensions`, dan `--disable-background-networking`.
2. **Isolasi Proses (PID Only):** DILARANG KERAS mematikan browser menggunakan nama proses (`taskkill /IM chrome.exe` atau `Stop-Process -Name chrome`) karena dapat mematikan browser pribadi milik User. Tutup browser HANYA berdasarkan PID spesifik proses yang dibuat sendiri.
3. **Pembersihan Resource Pihak Ketiga:** Halaman uji visual WAJIB dibersihkan dari tag analitik pihak ketiga (Google Analytics, Tag Manager, Facebook Pixel) untuk mencegah tercatatnya request palsu ke dashboard produksi.
4. **Mobile Viewport Accuracy:** Chrome headless memiliki lantai keras rendering jendela internal (`innerWidth` floor ~526px). Untuk menguji layout mobile secara akurat (320px, 360px, 414px), gunakan teknik wrapper iframe dengan lebar fixed di dalam halaman pembungkus besar.

## D.5 Accessibility (WCAG 2.2 Level AA)
- Semantic HTML tags (`<button>`, `<main>`, `<nav>`, `<input>`).
- Navigasi keyboard penuh dengan visible focus (`:focus-visible`).
- Kontras warna teks minimal 4.5:1 (teks normal) dan 3:1 (komponen antarmuka grafis).
- **ARIA Live Regions:** gunakan `aria-live="polite"` untuk konten asinkron (toast, status loading, hasil pencarian).
- Dukung `@media (prefers-reduced-motion: reduce)`.
- **Ukuran target sentuh (koreksi ver.claude):** syarat WCAG 2.2 **AA** adalah minimal **24x24 CSS px** (SC 2.5.8 Target Size Minimum). Angka **44x44** adalah level AAA (SC 2.5.5) dan dipakai sebagai **standar bawaan proyek** AgentForge karena lebih nyaman di HP. Tulis keduanya dengan label yang benar; jangan menyebut 44px sebagai syarat AA.
- **Kriteria baru WCAG 2.2 level A/AA yang sering terlewat:** Focus Not Obscured (2.4.11, elemen fokus tidak tertutup header sticky/cookie banner), Dragging Movements (2.5.7, setiap aksi seret punya alternatif klik), Consistent Help (3.2.6), Redundant Entry (3.3.7, jangan meminta data yang sama dua kali dalam satu alur), Accessible Authentication Minimum (3.3.8, login tidak boleh mewajibkan tes kognitif; izinkan tempel password dan password manager).

## D.6 Frontend security
- Validasi ulang seluruh data di sisi server.
- Hindari unsafe HTML rendering (`innerHTML`, `dangerouslySetInnerHTML`) tanpa sanitasi ketat (DOMPurify).
- Terapkan Content Security Policy (CSP) dengan nonces/hashes.
- Gunakan Subresource Integrity (SRI) untuk CDN eksternal.
- DILARANG menyimpan secrets, API private keys, atau database credentials di kode frontend atau client storage. Gunakan HttpOnly, Secure, SameSite cookies untuk session token.

## D.7 Kualitas UI praktis: anti-slop, checklist halaman, detail UX (BARU 24 Nov 2026)
*Dipindah dari `RESOURCES.md` (BLOK B 1.1, 1.2, 1.3, 3, 3.1) dan digabung dengan unggahan komunitas (IG #5, #13, #26, #33, #49, #60, #93, #101, #139, #157). Semua daftar di sini adalah alat EVALUASI, bukan larangan mutlak: gaya yang dipilih sadar dan dicatat alasannya di `DESIGN_SYSTEM.md` boleh dipakai. Referensi visual proyek tetap sumber kebenaran (`AGENTS.md` 20). Skill-nya ada di katalog `RESOURCES.md` BLOK B, pustaka dan referensinya di D.8.*

### D.7.1 Tiga pilar anti-slop
1. **Antarmuka**: tidak ada elemen visual tanpa fungsi (gradasi ungu-biru di semua kartu, kaca buram berlebihan, glow).
2. **Kode**: tidak ada komentar yang menjelaskan hal sepele, duplikasi fungsi, atau abstraksi tanpa tujuan.
3. **Teks**: tanpa pembuka klise ("Di era digital yang serba cepat ini...", "Tentu, ini kodenya!"), tanpa pola "Bukan X, tapi Y", tanpa buzzword; lugas, spesifik, membumi.

### D.7.2 Tanda aplikasi terlihat "vibecoded" (daftar evaluasi gabungan)
Gabungan daftar 44 butir lama dan daftar unggahan (#33, #60, #93); butir yang sama digabung.
- **Warna**: gradasi ungu ke biru mencolok; judul berteks gradasi; hitam pekat + ungu neon; aksen neon menyilaukan; pastel pucat berkontras rendah; pelangi tanpa hierarki semantik; mode gelap berkontras rendah; putih polos #FFFFFF tanpa kedalaman; warna bawaan (#2563EB) tanpa keputusan.
- **Tipografi**: Inter (atau Geist) di semua elemen tanpa hierarki; satu font satu bobot; pasangan Space Grotesk + Instrument Serif tanpa alasan merek; em-dash berhamburan; teks berteriak (huruf besar semua).
- **Tata letak**: tiga kartu fitur identik berjejer; bento grid dipaksakan; jarak antar-seksi tidak konsisten atau rata 16/16/16; radius raksasa (atau radius 8 di semua tempat); kartu dengan border warna di sisi kiri; lencana kecil mengambang di atas judul; kotak terminal palsu sebagai hiasan hero; tiga paket harga dengan kartu tengah "Paling Populer".
- **Dekorasi dan gerak**: glassmorphism tebal atau liquid glass; bola gradasi buram di latar; pola titik-titik; noise/grain; drop shadow hitam tebal; cahaya mengikuti kursor; fade-in berlebihan saat scroll; hover zoom pada semua gambar; tombol memudar lambat saat hover; panah bergerak otomatis di CTA; ikon sparkle untuk semua fitur AI.
- **Komponen**: shadcn bawaan tanpa penyesuaian tema; ikon generik di setiap tombol; centang hijau seragam di semua daftar fitur; layar berkedip tanpa skeleton.
- **Isi dan kejujuran**: testimoni fiktif (pelanggaran kejujuran data, bukan sekadar gaya); kalimat pemasaran kosong; tidak ada demo produk nyata; emoji di judul atau label; footer generik tanpa kontak nyata; tidak ada halaman Syarat dan Ketentuan atau Kebijakan Privasi.
- **Empat keputusan yang sering dilewatkan (#49)**: gaya (editorial, brutal, soft, retro), warna, font, tata letak harus diputuskan sadar sebelum membangun, bukan diserahkan ke bawaan template.

### D.7.3 Checklist halaman web siap tayang (gabungan)
Gabungan "17 Website Fixes", "Checklist Vibe-Coded Site", dan "20 hal website real" (#5). Butir SEO murni ada di R.3; butir keamanan di I.7.
1. Kontras teks minimal 4.5:1 (teks normal); indikator fokus keyboard tidak dihapus tanpa pengganti `:focus-visible`.
2. Area sentuh minimal 44x44 px; tidak ada scroll horizontal di 320 sampai 414 px; diuji di perangkat nyata.
3. Skeleton loading untuk data asinkron; indikator loading di setiap aksi yang butuh waktu; tombol dinonaktifkan selama request (cegah klik ganda).
4. Status kosong yang jujur dan informatif ("Belum ada data" + langkah berikutnya), tidak ada data karangan.
5. Validasi formulir tepat di bawah field yang salah; halaman atau pesan konfirmasi setelah kirim berhasil.
6. `font-display: swap`; `text-wrap: balance` pada judul; `font-variant-numeric: tabular-nums` pada harga, metrik, dan timer.
7. Favicon (.ico + SVG) dan apple-touch-icon; halaman 404 kustom dengan jalan pulang; halaman galat server (500) dengan bahasa awam, tombol coba lagi, dan jalan pulang.
8. Teks alt informatif pada gambar konten; gambar WebP/AVIF dengan `loading="lazy"` di bawah lipatan.
9. `rel="noopener noreferrer"` pada tautan `target="_blank"`.
10. CTA jelas di atas lipatan dan tetap mudah dijangkau di ponsel (sticky bila relevan).
11. Kontak nyata dan email resmi; Kebijakan Privasi dan Syarat Ketentuan; banner persetujuan cookie bila ada pelacak pihak ketiga.
12. Meta title/description unik dan gambar Open Graph per halaman (detail di R.3).
13. Alur utama dicoba dengan jaringan lambat dan koneksi yang putus saat mengirim: ada tanda memuat, isian tidak hilang, tidak terkirim dua kali.

### D.7.4 Detail UX yang membuat aplikasi terasa halus
Skeleton sesuai bentuk konten; optimistic update dengan rollback bila server gagal; command menu (Ctrl/Cmd+K) dan petunjuk shortcut; undo toast menggantikan modal konfirmasi untuk aksi yang bisa diurungkan; stale-while-revalidate; prefetch rute saat hover; placeholder BlurHash; View Transitions API; sheet swipe-to-dismiss di ponsel; animasi yang bisa diinterupsi; predictive back gesture; hit target luas; safe area insets (notch, home bar); `autocomplete="one-time-code"` untuk OTP; angka tabular; judul seimbang; sudut kontinu (squircle); proteksi idempotensi pada formulir transaksi; submenu safe triangle. Contoh komponen "objek nyata" (#111): tombol hapus yang harus ditahan, struk yang tercetak setelah bayar; pakai hanya bila sesuai karakter produk.

### D.7.5 Animasi
1. Tata letak final dulu, animasi belakangan. Urutan aman: cari peluang animasi (baca-saja) dan buang animasi yang tidak perlu sebelum menambah animasi baru.
2. Jangan animasikan aksi keyboard, area yang sangat sering dipakai, atau data fungsional.
3. Pilih kurva dan durasi dengan alasan (masuk layar: ease-out; jangan sekadar fade 0,3 detik); animasi harus bisa diinterupsi; hormati `prefers-reduced-motion`.
4. Animasikan properti komposit (transform, opacity) agar tidak tersendat.
5. **Pola animasi kecil (BARU 1.7.3; ide dari video "11 micro-interactions that feel hand-built", Den Kravchu, cara kerjanya ditulis sendiri).** Ini menu, bukan kewajiban: paling banyak dua atau tiga pola per produk, dicatat di `DESIGN_SYSTEM.md`, dan dipakai sama di semua halaman. Pola tanpa alasan pemakaian tetap termasuk "gerak tanpa fungsi" (modul `ui-desain-dan-visual.md` bagian 20).

| Pola | Gunanya | Cara aman |
|---|---|---|
| Isian tombol mengikuti arah kursor | Tombol utama terasa menanggapi | Lapisan di dalam tombol digeser dengan `transform`; kontras teks cukup di kedua keadaan |
| Tombol terbelah (aksi utama + pilihan lain) | Satu aksi dengan beberapa varian, mis. Simpan / Simpan dan kirim | Dua `<button>` dengan label sendiri; menunya bisa dipakai dengan keyboard |
| Pilihan warna yang menandai diri | Memilih warna atau varian produk | `radio` asli; pilihan ditandai bentuk (cincin atau centang) dan nama, bukan warna saja |
| Kolom isian yang membesar sesuai isi | Catatan, pesan, pencarian | `field-sizing: content` dengan lebar dan tinggi minimum serta maksimum, supaya isian kosong tidak menyusut dan tidak melebar di HP; ukurannya tidak dianimasikan |
| Garis fokus yang berpindah antar-isian | Menunjukkan isian yang aktif | Satu garis digeser dengan `transform` saat isian diklik atau disentuh; perpindahan lewat tombol Tab langsung (butir 2); penanda `:focus-visible` tetap ada |
| Garis bawah tautan yang tergambar | Tautan di menu atau judul | `transform: scaleX` pada garisnya; tautan di dalam paragraf tetap bergaris bawah saat diam |
| Cincin membesar | Memastikan pilihan atau sentuhan diterima | Sekali jalan dengan `transform` dan `opacity`, tidak berulang |
| Kartu masuk dari sisi | Isi baru akibat tindakan pengguna | Hanya saat isinya memang baru datang, bukan di setiap scroll |
| Bingkai bidik di sudut gambar | Menandai gambar yang bisa dibuka | Hanya galeri, toko, atau portofolio; ada tanda lain untuk layar sentuh |
| Stempel berputar | Hiasan merek | Hanya halaman promosi dan bila `DESIGN_SYSTEM.md` mencatatnya, paling banyak satu; berhenti sendiri dalam 5 detik atau punya tombol jeda (WCAG 2.2.2); diam bila pengguna mengurangi gerak |
| Baris daftar berubah menjadi tiket | FAQ, pesanan, atau tiket yang dibuka pelanggan | `<details>` atau tombol dengan `aria-expanded`; bentuk bergerigi hanya bila cocok dengan produknya |

Tiga pola terakhir hanya untuk halaman yang dilihat pelanggan (promosi, toko, portofolio), tidak untuk dasbor, kasir, atau formulir kerja. Semua pola kecuali stempel: 100 sampai 250 ms, memakai `transform` dan `opacity`, tetap berguna tanpa hover di layar sentuh, bisa disela, dan menjadi perubahan langsung pada `prefers-reduced-motion`. Efek yang bisa dibuat dengan CSS tidak memasang pustaka animasi.

### D.7.6 Pola halaman (#101) dan istilah desain (#157)
- **Pola halaman umum**: landing (hero, bukti, fitur, harga, FAQ, CTA), dasbor (navigasi samping, kartu metrik, tabel), daftar-detail, formulir bertahap (wizard), pengaturan (navigasi kiri + panel), halaman kosong pertama kali (onboarding). Pilih pola dari kebutuhan alur di `APP_FLOW.md`.
- **Memilih font (B2-#105)**: tentukan suasana dulu (serif terasa tradisional/tepercaya, sans-serif bersih/modern), utamakan keterbacaan di layar kecil, pasangkan satu font display untuk judul dengan satu font netral untuk isi, dan uji di berbagai ukuran. Contoh aman berbahasa Indonesia: Plus Jakarta Sans.
- **Istilah desain**: kerning (jarak sepasang huruf), tracking (jarak huruf satu blok), leading (jarak baris), optical centre (pusat yang terlihat, bukan pusat matematis), tabular numbers (lebar digit sama), layout shift (lompatan tata letak saat memuat), optimistic update, easing, ease-out, touch target, origin-aware animation (animasi berasal dari pemicunya), OKLCH (ruang warna perseptual), widow dan orphan (baris yatim di akhir/awal kolom), safe area, stagger (jeda bertahap antar elemen), line length (45 sampai 75 karakter), affordance (petunjuk cara pakai), combobox, interruptible animation, progressive disclosure (tampilkan detail bertahap), shared element transition, tinted neutral (abu-abu bernuansa warna), skeleton screen, empty state.

### D.7.7 Waktu muat (BARU 1.7.3)
1. **Web publik**: LCP (gambar atau teks terbesar tampil) paling lama 2,5 detik, INP (tanggapan saat ditekan) paling lama 200 ms, CLS (tata letak melompat) paling besar 0,1, pada persentil ke-75 kunjungan nyata; HP dan desktop dihitung terpisah (https://web.dev/articles/vitals). Pemantauan sesudah tayang: R.3.
2. **Sebelum ada pengunjung**: ukur halaman utama dengan Lighthouse mode HP. Lighthouse tidak bisa mengukur INP; pakai TBT sebagai gantinya. Hasil di laptop bukan janji untuk HP pengguna.
3. **Aplikasi internal dan desktop**: catat dua angka di perangkat yang biasa dipakai penggunanya: dari aplikasi dibuka sampai layar pertama tampil (bisa berupa layar login atau PIN), dan dari login diterima sampai layar utama bisa dipakai. Tanpa login, cukup satu angka. Stopwatch atau cap waktu di log sudah cukup; ambil nilai tengah dari tiga kali.
4. **Bandingkan dengan angka sebelumnya**, bukan hanya dengan batasnya. Angka awal serta ukuran JS, CSS, font, dan gambar terbesar dicatat di `docs/PROJECT.md`; perubahan yang membuatnya jelas lebih berat diberi alasan di laporan.
5. **Penyebab tersering**: gambar terlalu besar atau tanpa ukuran tetap; gambar utama diberi `loading="lazy"`; font dengan banyak bobot; pustaka dipasang untuk satu efek; data demo atau pustaka berat ikut di bundel awal; server tanpa kompresi dan cache berkas statis; judul atau gambar utama disembunyikan dulu demi animasi masuk, sehingga LCP terlambat.
6. **Kapan diukur**: halaman baru, menambah gambar, font, atau pustaka antarmuka, dan sebelum rilis. Tidak di setiap ubahan teks.

## D.8 Katalog pustaka komponen, ikon, dan referensi desain (BARU 1.5.0)
*Dipindah dari `RESOURCES.md` BLOK B saat pemilahan 1.5.0. Ini menu pilihan, bukan kewajiban; `DESIGN_SYSTEM.md` proyek tetap menang. Kecuali ditandai (V) = situs/proyek resmi yang sudah dicek, entri berasal dari unggahan komunitas dan belum diverifikasi: cek lisensi dan rantai pasok (`AGENTS.md` 46D) sebelum dipasang. Skill desain untuk agen tetap di `RESOURCES.md` BLOK B dan `ESSENTIAL_STACK.md`.*

### D.8.1 Pustaka komponen
| Nama | URL | Catatan |
|---|---|---|
| shadcn/ui (V), shadcn Charts | https://ui.shadcn.com, https://ui.shadcn.com/charts | Komponen disalin ke proyek; sesuaikan gayanya agar tidak generik. Grafiknya mengikuti tema |
| daisyUI (V) | https://github.com/saadeghi/daisyui | Kelas komponen di atas Tailwind |
| Storybook (V) | https://storybook.js.org | Mengembangkan dan mendokumentasikan komponen secara terisolasi |
| Astryx (Meta) | https://github.com/facebook/astryx | MIT, beta, React 19 + StyleX. Ganti design system = keputusan besar (ACC) |
| Cult UI | https://github.com/nolly-studio/cult-ui | MIT, registry shadcn, 150+ komponen |
| Bklit UI | https://github.com/bklit/bklit-ui | Grafik React di atas Visx dan Motion; komponen MIT, Studio proprietary |
| Magic UI, React Bits, Motion Primitives, Aceternity UI | https://magicui.design, https://reactbits.dev, https://motion-primitives.com, https://ui.aceternity.com | Komponen animasi React siap salin; pakai seperlunya (D.7.5) |
| Watermelon UI, Knowns UI | https://ui.watermelon.sh, https://ui.knowns.dev | Komponen siap salin |
| 21st.dev, Kokonut UI | https://21st.dev, https://21st.dev/@kokonutd | Marketplace komponen; Kokonut berisi komponen "objek nyata" (struk, tombol tahan) |
| shadcn-admin | https://github.com/satnaing/shadcn-admin | Templat dasbor admin |
| solid-glass, OpenUI | https://github.com/deeplethe/solid-glass, https://github.com/thesysdev/openui | Khusus produk AI: kartu tool-call, diff viewer; OpenUI (MIT) untuk UI yang dibuat model |
| Pico CSS | https://picocss.com | CSS tanpa class untuk halaman sederhana |
| Rune | https://github.com/anomalyco/rune | MIT. UI native Rust (desktop dan web), proyek baru (Okt 2026); bisa jalan tanpa layar, jadi agen bisa memotret hasilnya ke PNG |
| beUI | https://beui.dev | MIT, sekitar 250 komponen animasi React dan 100 React Native, dipasang lewat CLI shadcn; koleksi Pro terpisah dan berbayar (IG27-12) |
| Liquid Glass | https://github.com/bilalgursen/liquid-glass | MIT, kontrol kaca React berbasis WebGL; uji keterbacaan teks dan HP lambat dulu (IG27-8) |
| Looseleaf | https://github.com/kevintngo/looseleaf | MIT, 123 komponen gaya coretan tangan di atas API shadcn/ui; baru dan belum banyak dipakai (IG27-8) |
| Canvas UI | https://github.com/DavidHDev/canvas-ui | Efek WebGL di atas HTML asli. MIT + Commons Clause (komponennya tidak boleh dijual lagi). Efek penuh hanya di Chrome 157+; browser lain dan Android memakai versi sederhana (IG27-8) |
| Penpot, Onlook | https://penpot.app, https://onlook.com | Alternatif Figma open source; penyunting visual kode |

### D.8.2 Animasi, 3D, dan ikon
| Nama | URL | Catatan |
|---|---|---|
| Motion (V) | https://motion.dev | Animasi deklaratif React/Vue; dokumentasinya punya `llms.txt` |
| GSAP, anime.js, React Spring | https://gsap.com, https://animejs.com, https://react-spring.dev | Cek lisensi GSAP sebelum pemakaian komersial |
| Threlte, Spline, COBE | https://threlte.xyz, https://spline.design, https://github.com/shuding/cobe | 3D untuk Svelte; desain 3D sematan; globe WebGL sekitar 5 KB |
| Three.js | https://github.com/mrdoob/three.js | MIT, dasar 3D di web; muat hanya di halaman yang memakainya (D.7.7) |
| Tegaki, Hairline, ascii.rest | https://github.com/gkurt/tegaki, https://github.com/lucasmarkes/hairline, https://github.com/bas3line/ascii | MIT. Animasi tulisan tangan; gambar garis isometrik yang mengikuti kursor; animasi karakter ASCII (IG27-8) |
| css-doodle, Spectral.js | https://github.com/css-doodle/css-doodle, https://github.com/rvanwijnen/spectral.js | MPL-2.0 dan MIT. Pola latar dari CSS; campuran warna seperti cat, mis. untuk gradasi (IG27-8) |
| GLSL Studies, Cloud Lab | https://github.com/gokayfem/glsl-studies, https://github.com/lovisdotio/cloud-lab | MIT. Seribu contoh shader; awan 3D WebGL 2. Berat di HP: sediakan gambar diam pengganti (IG27-8) |
| MapToPoster | https://github.com/originalankur/maptoposter | MIT, Python. Poster peta kota; cek atribusi data petanya sebelum dipakai komersial (IG27-8) |
| Lucide, Tabler Icons (V) | https://lucide.dev, https://github.com/tabler/tabler-icons | Ikon SVG konsisten; pilih satu set per proyek |

### D.8.3 Inspirasi dan referensi
- **Galeri situs**: https://godly.website, https://landdding.com, https://recent.design, https://motionsites.ai, https://mobbin.com (layar aplikasi nyata).
- **Per bagian halaman**: footer.design, navbar.gallery, pricingpages.design, cta.gallery, supahero.io, header.design, unsection.com, designspells.com (micro-interaction).
- **Nama komponen yang benar**: https://component.gallery.
- **Warna, latar, font**: https://realtimecolors.com, https://haikei.app, grainient.supply, fontinlogo.com.
- **Gerak**: https://jitter.video, https://swishy.ai.
- **Panduan desain dalam Markdown (`DESIGN.md`)**: https://sitepeel.dev (token desain dari situs), https://designmd.app, https://styles.refero.design, https://getdesign.md.
- Referensi nyata lebih membantu agen daripada "buat bagus", tetapi yang diambil adalah pola; menyalin aset atau tampilan utuh milik orang lain melanggar hak cipta. Layanan pratinjau publik (mis. ht-ml.app) tidak untuk halaman berisi data atau kunci.

---

