<!-- Pecahan playbook. Master utuh disimpan User di luar kit; jangan diedit di sini, buat ulang lewat tools/pecah_playbook.py --sumber <master>. -->

# BLOCK V — DATA PROTECTION, PRIVACY (UU PDP NO. 27/2022 + PP 33/2026) & PCI DSS v4.0.1

## V.1 Data classification
Public, Internal, Confidential, dan Restricted / PII (Personally Identifiable Information).

## V.2 Indonesian Privacy Law (UU No. 27 Tahun 2022 / UU PDP & PP 33/2026)
- Masa transisi 2 tahun UU PDP telah berakhir pada **Oktober 2024**. UU PDP saat ini telah **berlaku penuh dan memiliki sanksi administratif serta pidana yang mengikat**.
- Peraturan Pemerintah No. 33 Tahun 2026 (PP 33/2026) merupakan peraturan pelaksana UU PDP (berlaku mulai 16 Januari 2027).
- Pemrosesan data pribadi wajib memiliki dasar pemrosesan yang sah (*lawful basis*). Tunjuk Pejabat Pelindungan Data Pribadi (DPO) bila memenuhi kriteria pemrosesan berskala besar/sensitif.
- **Notifikasi Kebocoran Data (Pasal 46):** dalam hal terjadi kebocoran data (*data breach*), Pengendali Data Pribadi WAJIB menyampaikan pemberitahuan tertulis kepada subjek data dan lembaga berwenang paling lambat **3 x 24 jam**.

**Rincian PP 33/2026 & implikasi rekayasa (BARU ver.claude, dicek 2026-11-23):**
- PP 33/2026 ditetapkan dan diundangkan **16 Juli 2026**, terdiri atas **225 pasal**, dan **mulai berlaku 16 Januari 2027** (masa transisi 6 bulan). UU PDP sendiri sudah berlaku penuh sejak Oktober 2024.
- Sanksi administratif dalam PP dapat mencapai denda **hingga 2% dari pendapatan/penerimaan tahunan** (dilaporkan media sebagai Pasal 185), dan satu pelanggaran dapat dikenai lebih dari satu sanksi.
- Per September 2026, Lembaga Pelindungan Data Pribadi dilaporkan **belum terbentuk penuh**; sejumlah ketentuan teknis (mis. asesmen adekuasi negara tujuan transfer data) menunggu lembaga itu. Kewajiban UU PDP tetap berjalan.
- *Status verifikasi:* ringkasan di atas berasal dari pemberitaan dan basis data hukum sekunder; nomor pasal dan angka WAJIB dicocokkan dengan naskah resmi di JDIH Setneg sebelum dipakai untuk keputusan hukum. Playbook ini bukan nasihat hukum.

**Terjemahan ke kebutuhan teknis (ver.claude):**
- **Data pribadi spesifik** (UU PDP Pasal 4 ayat 2: data kesehatan, biometrik, genetika, catatan kejahatan, data anak, data keuangan pribadi, dan data lain sesuai peraturan) = kelas **Restricted**: enkripsi at-rest per kolom/berkas bila memungkinkan, akses berbasis peran + audit log baca, tidak dikirim ke layanan pihak ketiga (termasuk penyedia LLM) tanpa dasar pemrosesan dan kajian.
- **Data HR/payroll** (gaji, NIK, NPWP, rekening, data keluarga/anak karyawan) termasuk data pribadi; sebagian masuk kategori spesifik. Sistem HR/ERP wajib memperlakukannya sebagai Restricted.
- **Penilaian dampak (DPIA):** wajib untuk pemrosesan berisiko tinggi (data spesifik skala besar, profiling/keputusan otomatis, pemantauan sistematis, pemrosesan data anak). Hasilnya dicatat di `ARCHITECTURE.md` bagian 5 + ADR.
- **Hak subjek data:** sediakan mekanisme akses, koreksi, penghapusan/anonimisasi (lihat G.4), penarikan persetujuan, dan keberatan atas keputusan otomatis. Rancang data model agar data satu orang bisa ditemukan dan dihapus lintas tabel, cache, berkas, dan backup terjadwal. Produk dengan akun pengguna menyediakan jalan yang mudah ditemukan untuk meminta hapus akun dan data; yang wajib disimpan (mis. faktur) disebutkan.
- **Transfer lintas negara:** hosting, backup, layanan email, analitik, dan **API LLM** di luar Indonesia termasuk transfer data pribadi ke luar negeri. Catat negara/penyedia di `ARCHITECTURE.md` bagian 4 dan dasar transfernya.
- **Retensi:** setiap tabel/berkas yang memuat data pribadi punya masa simpan tertulis dan job penghapusan terjadwal; log dan backup ikut dihitung.
- **Pejabat PDP (PPDP/DPO):** catat siapa narahubungnya bila kriteria wajib terpenuhi.

## V.3 Payment and financial data (PCI DSS v4.0.1)
Gunakan provider pembayaran pihak ketiga tersertifikasi PCI DSS Level 1 bila memungkinkan. Jika mengelola data kartu, patuhi standar **PCI DSS v4.0.1** (versi aktif sejak Juni 2024). DILARANG menyimpan Card Verification Value (CVV/CVC) atau data PIN setelah otorisasi.

---

