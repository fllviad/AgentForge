# ATURAN BISNIS

Daftar pendek aturan yang memengaruhi uang, hak akses, batas paket, nasib data, atau angka yang dilihat pengguna. Aturan lain tidak
ditulis di sini. Satu aturan satu baris; bila berubah, barisnya diganti di task yang sama (riwayatnya ada di git).

- Status: `DISAHKAN <tanggal>` (keputusan User), `DIPUTUSKAN, BELUM DIBANGUN <ID task>` (kode belum mengikuti keputusan User),
  `SEMENTARA` (menunggu keputusan), `BELUM` (hanya ada di kode), `BERTENTANGAN` (kode, dokumen, layar, atau skema berbeda dan belum
  diputuskan; tulis dua sisinya di kolom Nilai).
- Kolom Nilai menyebut nama konstanta bila ada, supaya angkanya tidak disalin di dua tempat. Nilai yang hanya ada di database ditulis
  "nilai di database, menurut <dokumen, tanggal>".
- Diisi dari hasil `/peta-bisnis`; letaknya di proyek: `docs/ATURAN_BISNIS.md`.

| Aturan | Nilai atau konstanta | Status | Kode | Tes |
|---|---|---|---|---|
| *[Contoh: lama masa coba]* | *[`TRIAL_HARI`]* | *[DISAHKAN 2026-01-15]* | *[`app/langganan.py:20`]* | *[`tests/test_langganan.py`]* |
