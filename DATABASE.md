# DATABASE.md (Desain Database Proyek)

Dokumen ini mencatat PILIHAN KONKRET database proyek ini: konvensi, kamus data, invarian, dan kebijakan hapus. Aturan umumnya ada di playbook Block AQ (berlaku untuk semua stack); dokumen ini boleh menambah aturan, tidak boleh melonggarkan Block AQ. Lokasi di proyek: `docs/DATABASE.md`.

Cara mengisi: tulis yang BENAR-BENAR dipakai di kode (bukti: berkas skema/migrasi), bukan rencana. Bagian yang belum berlaku diisi "Tidak berlaku: <alasan>"; jangan dikosongkan. Agent membaca dokumen ini sebelum menulis query, skema, atau migrasi (Block AQ.1), dan memperbaruinya bila task mengubah skema. Rujuk nama fungsi, tes, konstanta, atau berkas, bukan nomor baris (nomor baris cepat bergeser; AR.5). Ringkasan entitas utama tetap di `ARCHITECTURE.md` bagian 2.

---

## 1. Mesin dan akses
- Database dan versi: `[mis. PostgreSQL 16 / SQLite bawaan]`
- Cara kode mengakses database: `[mis. psycopg2 dengan parameter terikat / ORM X / rusqlite]`
- Lokasi skema dan migrasi: `[mis. db/schema.sql + db/migrations/NNN_nama.sql]`
- Siapa dan kapan migrasi dijalankan ke data asli: `[mis. User dengan ACC + cadangan dulu (server) / otomatis saat aplikasi desktop dibuka, dengan cadangan otomatis sebelumnya]` (AGENTS.md 11; AQ.9)
- Perilaku database yang SUDAH dibuktikan (AQ.1), beserta tes atau `SELECT` pembuktinya: `[mis. foreign key aktif secara bawaan: tes X; zona sesi: UTC]`

## 2. Konvensi penamaan
| Objek | Konvensi | Contoh dari skema proyek |
|---|---|---|
| Tabel | `[mis. snake_case, jamak, Inggris]` | `[...]` |
| Kolom | `[...]` | `[...]` |
| Kunci primer | `[mis. id INTEGER/BIGSERIAL]` | `[...]` |
| Foreign key | `[mis. <tabel_tunggal>_id]` | `[...]` |
| Waktu | `[mis. created_at TIMESTAMPTZ; tanggal kalender *_date DATE]` | `[...]` |
| Bahasa nama | `[mis. nama objek Inggris; pesan galat bahasa pengguna]` | |

Proyek yang sudah berjalan: catat konvensi yang ada, termasuk penyimpangannya, dan aturan untuk objek BARU.

## 3. Tipe data baku
| Jenis nilai | Tipe | Catatan |
|---|---|---|
| Uang | `[mis. INTEGER rupiah utuh / NUMERIC(14,2)]` | Batas atas divalidasi di server: `[nama konstanta]` |
| Waktu kejadian | `[mis. TIMESTAMPTZ (UTC)]` | |
| Tanggal kalender | `[mis. DATE / teks YYYY-MM-DD lokal]` | |
| Zona waktu bisnis | `[mis. Asia/Jakarta]` | Helper tunggal: `[nama fungsi dan berkas]` |
| Status/enum | `[mis. TEXT + CHECK (...)]` | |
| Boolean | `[...]` | |

## 4. Kamus data
Arti tabel dan kolom yang TIDAK jelas dari namanya. Satu kolom satu makna (AQ.2).

| Tabel.kolom | Arti | Satuan / nilai sah | Ditulis oleh |
|---|---|---|---|
| `[...]` | `[...]` | `[...]` | `[modul/fitur]` |

## 5. Invarian data
Aturan yang harus SELALU benar, dan tes yang menguncinya (AQ.4). Setiap fitur yang menyentuh data ini wajib menjaga dan menguji invariannya.

| Invarian | Tes pengunci |
|---|---|
| `[mis. saldo akun = saldo awal + efek semua transaksi]` | `[nama tes]` |

## 6. Kebijakan hapus per tabel
| Tabel | Kebijakan (permanen / arsip / disimpan selamanya / penanda hapus) | Alasan |
|---|---|---|
| `[...]` | `[...]` | `[...]` |

Catatan otomatis (dibuat sistem, mis. anggaran bulanan, tagihan rutin): tulis arti "dihapus pengguna" dan cara mencegahnya dibuat ulang (AQ.5).

## 7. Satu sumber aturan batas hak
Fungsi/klausa tunggal untuk batas paket, peran, tenant, atau batas riwayat yang WAJIB dipanggil semua query baru (AQ.8): `[nama fungsi dan berkas, atau "Tidak berlaku"]`.

## 8. Migrasi dan database tes
- Pelacak versi: `[mis. PRAGMA user_version / tabel schema_migrations + checksum]`
- Cadangan sebelum migrasi: `[cara dan lokasi]`
- Database tes: `[nama-nama yang sah, satu pintu menjalankan tes, penjaga di kode]` (AQ.10)
- Operasi destruktif pada berkas data (pulihkan cadangan, impor yang menimpa): salinan pengaman dan jalan mundur yang diuji (AQ.11): `[fungsi dan tes, atau "Tidak berlaku"]`
- Hal yang pernah salah dan aturannya: rujuk entri `docs/LESSONS.md` berlabel `database`/`migrasi`.
