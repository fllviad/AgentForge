# DESIGN_SYSTEM.md (Design System & UI/UX Guidelines)

Dokumen ini berfungsi sebagai panduan identitas visual, komponen antarmuka, dan pengalaman pengguna (UI/UX) untuk proyek. Dokumen ini membantu AI Agent dan pengembang menjaga konsistensi visual saat merancang atau memperbarui antarmuka aplikasi.

---

### Prinsip Utama Penggunaan & Sumber Eksternal:
- **Kesesuaian Proyek**: Sistem desain harus disesuaikan dengan kebutuhan, target pengguna, dan platform proyek. Proyek sederhana tidak perlu dipaksa menerapkan token atau komponen yang terlalu rumit.
- **Acuan Utama**: Dokumen `DESIGN_SYSTEM.md` yang telah disetujui bersama pengguna merupakan acuan utama implementasi desain antarmuka.
- **Interaksi dengan Sumber / Skill Eksternal**: Skill desain pihak ketiga (seperti *Taste Skill*, *Impeccable*, *Apple Design*, atau katalog referensi di `RESOURCES.md`) dapat digunakan untuk analisis, perbandingan, atau rekomendasi implementasi. Sumber eksternal **tidak boleh secara otomatis menimpa** keputusan desain proyek. AI Agent boleh menyampaikan usulan perbaikan dengan alasan dan dampaknya, namun perubahan desain yang signifikan tetap memerlukan persetujuan pengguna.
- **Pemisahan Peran Dokumen**: `DESIGN_SYSTEM.md` mengatur *bagaimana tampilan visual dan interaksi dirancang*; kebutuhan produk didefinisikan di `PRD.md`, alur interaksi dan logika sistem di `APP_FLOW.md`, spesifikasi teknis di `ARCHITECTURE.md`, dan rincian pekerjaan teknis di `TASKS.md`. Istilah desain dapat merujuk ke `GLOSSARY.md`.
- **Bagian yang Tidak Relevan**: Semua bagian wajib diisi. Bila suatu bagian memang tidak berlaku (mis. proyek backend tanpa UI), tulis "Tidak berlaku: <alasan>"; jangan dikosongkan atau dihapus.

---

## 1. DESIGN PHILOSOPHY

Bagian ini mendefinisikan kepribadian visual, prinsip interaksi, dan kesan yang ingin dirasakan oleh pengguna saat berinteraksi dengan aplikasi.

**Karakter & Identitas Visual Produk:**
- *[Tuliskan kepribadian desain, misalnya: Bersih & Menenangkan (Calm & Restrained), Profesional & Korporat, Ceria & Edukatif, atau Minimalis Utilitarian]*
- *Kesan Utama*: Fokus pada keterbacaan yang tinggi, hierarki informasi yang jernih, dan pemanfaatan ruang kosong (*whitespace*) yang teratur tanpa hiasan yang membebani performa.

**Prinsip Desain Pokok:**
1. **Fungsi Mendahului Dekorasi**: Setiap elemen visual harus memiliki alasan kegunaan, bukan sekadar pemanis layar.
2. **Konsistensi Hierarki**: Ukuran, kontras, dan spasi digunakan secara konsisten untuk memandu perhatian pengguna.
3. **Umpan Balik Instan & Jelas**: Setiap aksi pengguna (klik, simpan, hapus) harus menghasilkan respons visual yang dapat dipahami seketika.

**Pedoman Gaya & Elemen yang Diwaspadai:**
- *Elemen yang Perlu Kehati-hatian*: Penggunaan gradasi warna mencolok (ungu-biru), efek kaca buram tebal (*glassmorphism*), border pelangi, dekorasi bento grid berlebihan, atau ikon kilau (*sparkle*) sebaiknya dihindari jika tidak memiliki relevansi merek yang kuat.  
  *(Daftar tanda "vibecoded" di playbook D.7.2 (dipindah dari `RESOURCES.md` BLOK B) dapat digunakan sebagai checklist evaluasi kualitas mandiri, bukan sebagai larangan mutlak. Jika gaya tertentu memang dipilih secara sadar dan sesuai konteks produk, cantumkan alasan pemilihannya di sini).*

---

## 2. COLORS (Token Warna)

Definisikan palet warna fungsional produk. Pastikan setiap token warna memiliki tujuan penggunaan yang jelas dan memenuhi standar kontras keterbacaan (WCAG AA).

| Nama Token | Kode HEX / Variabel | Peruntukan & Panduan Penggunaan |
|---|---|---|
| **Primary** | `#[HEXCODE]` | Warna utama identitas merek; digunakan untuk tombol tindakan utama (CTA), tautan aktif, dan penanda fokus. |
| **Secondary** | `#[HEXCODE]` | Warna pendukung; digunakan untuk tombol sekunder, lencana pendukung, atau aksen minor. |
| **Background** | `#[HEXCODE]` | Warna latar belakang kanvas utama aplikasi (misal: putih bersih atau abu-abu terang netral). |
| **Surface** | `#[HEXCODE]` | Warna latar kartu, modal, atau panel yang berada di atas latar utama untuk menciptakan elevasi. |
| **Text (Main)** | `#[HEXCODE]` | Warna teks utama untuk judul dan konten pokok (wajib memiliki rasio kontras tinggi terhadap Background). |
| **Text (Muted)** | `#[HEXCODE]` | Warna teks sekunder untuk keterangan pendukung, placeholder formulir, atau metadata tanggal. |
| **Border** | `#[HEXCODE]` | Warna garis batas pemisah antar-komponen atau batas tepi kartu/kolom input. |

**Warna Semantik (Semantic Colors):**
- **Success**: `#[HEXCODE]` — Konfirmasi keberhasilan, status selesai, atau pesan valid.
- **Warning**: `#[HEXCODE]` — Peringatan kehati-hatian, proses tertunda, atau perhatian penting.
- **Error / Danger**: `#[HEXCODE]` — Indikator kegagalan, pesan validasi salah, atau aksi destruktif (hapus).
- **Info**: `#[HEXCODE]` — Informasi netral atau petunjuk kontekstual.

**Mode Gelap (Dark Mode - Opsional):**
- *[Jika aplikasi mendukung mode gelap, cantumkan pemetaan token warna di sini. Pastikan kontras teks tetap memenuhi rasio minimal 4.5:1 terhadap latar gelap. Dark mode tidak diwajibkan jika produk tahap awal tidak membutuhkannya].*

*(Catatan: Jangan mengarang kode HEX final jika pengguna belum menentukannya. AI Agent boleh merekomendasikan palet warna yang harmonis beserta alasannya, namun keputusan akhir tetap berada di tangan pengguna).*

---

## 3. TYPOGRAPHY

Panduan pemilihan keluarga font, hierarki ukuran, ketebalan, dan jarak baca untuk memastikan teks nyaman dibaca di berbagai perangkat.

- **Font Family Utama**: *[Misal: Inter, Roboto, SF Pro, atau font sistem; jelaskan alasan pemilihannya]*
- **Font Fallback**: `system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif` *(Memastikan teks langsung terbaca cepat sebelum font kustom selesai dimuat)*.

**Hierarki Tipografi:**
| Tingkatan | Ukuran / Line Height | Ketebalan (Weight) | Penggunaan Semantik |
|---|---|---|---|
| **H1 (Heading 1)** | `32px / 1.2` (misal) | Bold (700) | Judul utama halaman (Gunakan satu H1 per halaman pada konteks web/HTML). |
| **H2 (Heading 2)** | `24px / 1.3` (misal) | Semi-Bold (600) | Judul seksi utama atau grup konten. |
| **H3 (Heading 3)** | `18px / 1.4` (misal) | Medium (500) | Sub-seksi atau judul kartu komponen. |
| **Body (Teks Utama)** | `15px - 16px / 1.5` | Regular (400) | Paragraf bacaan, teks form, dan isi artikel. |
| **Caption / Small** | `12px - 13px / 1.4` | Regular (400) | Catatan kaki, label bantuan, atau badge tanggal. |

*(Catatan: Aturan satu H1 per halaman diterapkan untuk struktur web semantik dan SEO. Pada aplikasi native mobile atau platform non-HTML, sesuaikan dengan hierarki tampilan yang relevan).*

---

## 4. SPACING, RADIUS & SHADOW

Skala terukur untuk menjaga konsistensi jarak antar-komponen dan kedalaman visual tanpa dekorasi yang berlebihan.

**Skala Spasi (Spacing Scale):**
Gunakan kelipatan yang konsisten (misalnya berbasis 4px atau 8px):
- `4px` (xs): Jarak rapat antar-ikon dengan teks pendek.
- `8px` (sm): Jarak dalam pada tombol kecil atau antar-elemen formulir.
- `12px` (md): Jarak antar-komponen kecil.
- `16px` (lg): Padding standar di dalam kartu atau kontainer formulir.
- `24px` (xl): Jarak spasi antar-blok kartu atau seksi konten.
- `32px - 48px` (2xl): Jarak pemisah besar antar-bagian halaman utama.

**Sudut Lengkung (Border Radius):**
- *Tombol & Input*: `6px - 8px` (Lengkungan rapi yang modern dan netral).
- *Kartu & Modal*: `8px - 12px` (Memberikan batasan permukaan yang tegas).
- *Badge / Pill*: `9999px` (Sudut membulat penuh).
*(Hindari radius raksasa yang memakan ruang konten kecuali menjadi bagian kuat dari identitas merek).*

**Elevasi & Bayangan (Shadow):**
- *Flat (Tanpa Bayangan)*: Menggunakan border tipis `1px` netral untuk tampilan minimalis.
- *Shadow Ringan (Default Kartu)*: `0 1px 3px rgba(0,0,0,0.08)` untuk mengangkat kartu sedikit di atas latar.
- *Shadow Melayang (Dropdown / Modal)*: `0 4px 12px rgba(0,0,0,0.12)` untuk elemen interaktif yang menutupi konten lain.
*(Hindari bayangan hitam pekat dan tebal yang mengotori tampilan visual).*

---

## 5. COMPONENTS

Standar perilaku dan wujud komponen antarmuka yang dipakai berulang:

### A. Tombol (Buttons)
- **Tombol Utama (Primary)**: Latar warna Primary, teks kontras tinggi, digunakan hanya untuk satu tindakan terpenting di layar.
- **Tombol Sekunder (Secondary / Outline)**: Latar transparan dengan border tipis atau latar Surface netral.
- **Tombol Bahaya (Destructive)**: Menggunakan warna Error untuk tindakan yang tidak bisa dibatalkan (misal: Hapus Akun).
- **Status Interaksi**: Wajib mendefinisikan perubahan visual saat *Hover* (sedikit menggelap/terang), *Active/Press* (efek klik), *Focus* (cincin fokus yang terlihat jelas), dan *Disabled* (warna pudar dan kursor dilarang).

### B. Kartu (Cards)
- Tempat mengelompokkan informasi terkait.
- Menggunakan latar warna Surface, border tipis, dan padding yang seragam (misal: 16px).
- Jika kartu dapat diklik, berikan indikasi interaksi yang halus (misal: sedikit perubahan border atau elevasi saat kursor melintas).

### C. Lencana & Label (Badges / Pills)
- Menampilkan status ringkas (misal: "Aktif", "Tertunda", "Gagal").
- Menggunakan latar belakang lembut dengan teks berwarna semantik yang sesuai. Hindari warna pekat yang mendominasi perhatian layar.

### D. Ikonografi (Icons)
- Gunakan koleksi ikon SVG yang konsisten dari satu pustaka terpercaya (seperti Lucide Icons atau Tabler Icons).
- Pastikan ketebalan garis (*stroke weight*) dan gaya visual ikon seragam di seluruh aplikasi.
- Selalu sediakan teks label penyerta atau label aksesibilitas (*aria-label*) jika ikon digunakan sebagai tombol mandiri.

### E. Mikro-Interaksi & Animasi (Micro-interactions)
- Animasi harus memiliki tujuan fungsional: mengonfirmasi interaksi, memandu perpindahan halaman, atau menunjukkan proses yang sedang berjalan.
- Gunakan transisi CSS yang ringan (durasi 100ms – 250ms): *ease-out* untuk elemen yang masuk layar, *ease-in-out* untuk yang berpindah tempat.
- Pola animasi kecil yang dipakai produk ini (paling banyak dua atau tiga, dipilih dari playbook D.7.5): [contoh: garis bawah tautan yang tergambar; atau "tidak ada"].
- Hindari pemakaian pustaka animasi yang terlalu berat jika interaksi hanya membutuhkan transisi sederhana. Hormati pengaturan pengguna yang menonaktifkan animasi (`prefers-reduced-motion`).

---

## 6. STATES (Panduan Tampilan Kondisi Komponen & Layar)

Selaras dengan alur di `APP_FLOW.md`, setiap komponen atau halaman yang memproses data harus memiliki panduan visual untuk 4 kondisi utama:

1. **Memuat (Loading State)**:
   - Tampilkan indikator proses yang proporsional. Gunakan *Skeleton Loader* abu-abu dengan bentuk yang menyerupai konten asli untuk halaman daftar data, atau indikator pemuat kecil di dalam tombol saat form dikirimkan.
   - Hindari layar putih kosong atau kedipan layar mendadak.
2. **Kosong (Empty State)**:
   - Tampilkan ilustrasi atau teks penjelasan ramah ketika belum ada data.
   - **Prinsip Jujur**: Jangan pernah menampilkan data angka nol fiktif atau tabel kosong tanpa instruksi. Sertakan tombol aksi awal yang jelas (misal: *"Belum ada catatan. Klik tombol di bawah untuk membuat catatan pertama"*).
   - Data tiruan untuk pratinjau desain wajib dilabeli `"contoh demo"`.
3. **Galat (Error State)**:
   - Tampilkan pesan kesalahan dengan bahasa manusia yang santun dan solutif.
   - Berikan arahan langkah pemulihan (misal: tombol *"Coba Lagi"* atau *"Kembali"*).
   - Dilarang keras menampilkan kode galat teknis internal, jejak database, atau informasi sensitif peladen ke hadapan pengguna biasa.
4. **Berhasil (Success State)**:
   - Konfirmasi visual singkat bahwa aksi pengguna telah selesai (misal: centang hijau, notifikasi mengambang/toast, atau perubahan status seketika).

*(Catatan: Tidak semua layar membutuhkan keempat state. Halaman statis tidak perlu dipaksa memiliki empty state atau loading skeleton).*

---

## 7. RESPONSIVE BEHAVIOUR

Panduan bagaimana tata letak antarmuka menyesuaikan diri secara mulus di berbagai ukuran layar:

**Titik Henti Layar (Breakpoints Standar):**
- **Mobile**: `< 640px` (fokus pada tata letak satu kolom vertikal, navigasi bawah atau menu geser).
- **Tablet**: `640px - 1024px` (tata letak dua kolom adaptif).
- **Desktop**: `> 1024px` (tata letak multi-kolom penuh dengan bilah samping/sidebar).
- **Ukuran foto:** `390`, `768`, `1440` px. Ganti bila proyek tidak mendukung semuanya, mis. aplikasi desktop: lebar jendela terkecil dan yang biasa dipakai.

**Prinsip Desain Responsif:**
- **Bukan Sekadar Mengecilkan Tampilan**: Desain untuk ponsel bukan mengecilkan antarmuka desktop, melainkan menyusun ulang hierarki prioritas konten secara ergonomis untuk pengoperasian satu tangan.
- **Ukuran Target Sentuh (Touch Target)**: Pada layar sentuh (mobile), seluruh tombol dan elemen interaktif wajib memiliki area sentuh minimal **44 x 44 px** agar mudah ditekan tanpa salah sentuh.
- **Penanganan Teks Panjang**: Tentukan aturan pemotongan teks (*text truncation / ellipsis*) atau pembungkusan baris agar tata letak tidak rusak ketika pengguna memasukkan nama atau kalimat yang sangat panjang.
- **Pengujian Nyata**: Uji tampilan pada berbagai lebar layar ponsel nyata (seperti 320px, 360px, 390px, 414px), bukan hanya berasumsi benar lewat jendela browser yang diperkecil.

---

## 8. ACCESSIBILITY (A11y / Aksesibilitas)

Aksesibilitas bukan sekadar fitur pelengkap, melainkan standar mutu agar aplikasi dapat digunakan secara nyaman oleh semua orang, termasuk mereka yang memiliki keterbatasan visual atau fisik:

1. **Rasio Kontras Warna (Contrast Ratio)**:
   - Teks normal wajib memiliki rasio kontras minimal **4.5:1** terhadap warna latar belakangnya (standar WCAG 2.1 AA).
   - Teks berukuran besar (> 24px) atau teks tebal (> 18px) memiliki rasio kontras minimal **3:1**.
   - Komponen antarmuka grafis dan penanda form wajib memiliki kontras minimal **3:1** terhadap latar sekitarnya.
2. **Navigasi Keyboard Penuh**:
   - Seluruh elemen yang dapat diklik atau diisi wajib dapat dijangkau dan dioperasikan menggunakan tombol `Tab`, `Enter`, dan `Spasi` pada keyboard.
   - **Cincin Fokus (Focus Ring)**: Dilarang keras menghapus garis fokus (`outline: none`) tanpa menyediakan penanda fokus pengganti yang terlihat jelas saat pengguna berpindah elemen menggunakan keyboard.
3. **Penyampaian Informasi Multi-Indera**:
   - Jangan pernah menyampaikan status atau instruksi **hanya melalui warna saja**. Selalu sertakan ikon atau teks penjelas (misal: pesan kesalahan tidak hanya berupa border merah, tetapi disertai teks pesan galat dan ikon tanda seru).
4. **Nama Aksesibel & Label Formulir**:
   - Setiap kolom isian formulir wajib memiliki `<label>` yang terhubung secara eksplisit.
   - Tombol yang hanya memuat ikon (tanpa teks visual) wajib memiliki atribut label aksesibel (seperti `aria-label="Tutup jendela"`).
5. **Teks Alternatif Gambar (Alt Text)**:
   - Gambar yang memuat informasi wajib memiliki deskripsi teks alternatif (`alt`) yang menjelaskan maknanya.
   - Gambar yang murni berfungsi sebagai dekorasi grafis diberi atribut `alt=""` atau ditandai sebagai elemen presentasi agar tidak membingungkan pengguna pembaca layar (*screen reader*).
6. **Preferensi Pengguna (Reduced Motion)**:
   - Sediakan kueri media `@media (prefers-reduced-motion: reduce)` untuk mematikan atau meminimalisir animasi bagi pengguna yang mengalami gangguan vestibular atau sensitivitas gerak.

*(Peringatan: Menerapkan beberapa aturan desain di atas adalah langkah awal yang sangat baik, namun tidak otomatis menjadikan aplikasi "100% tersertifikasi WCAG". Kepatuhan penuh membutuhkan audit pengujian fungsional yang menyeluruh).*

---

## 9. PERTANYAAN & KEPUTUSAN TERTUNDA (OPEN)

Catat di sini keputusan desain yang belum diambil, jangan menebak. Bila semua sudah diputuskan, tulis "Tidak ada pertanyaan terbuka per <tanggal>".

| No | Pertanyaan / Keputusan Tertunda | Dampak Jika Ditunda | Penanggung Jawab | Status |
|---|---|---|---|---|
| 1 | *[Misal: Mode gelap didukung di rilis pertama?]* | *[Misal: token warna gelap belum dibuat]* | User | `[OPEN]` |
