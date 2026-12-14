# Technical Design - [NAMA FITUR]

> Dokumen ini menjelaskan rancangan teknis SATU fitur besar untuk developer dan engineer (manusia): masalah,
> pilihan yang ditimbang, rancangan yang dipilih, dan cara mengujinya. Satu berkas per fitur besar
> (`docs/manusia/technical-design-<fitur>.md`). Disusun agent dari task, ADR, dan kode; diekspor ke PDF dengan
> `tools/buat_pdf.py`. Templat AgentForge (modul dokumentasi-dan-laporan bagian 29 F).

Versi aplikasi: [x.y.z] | Status: [usulan / disetujui / selesai] | Task: [Txxx]

## 1. Masalah dan tujuan
[Apa yang diselesaikan, untuk siapa, dan kriteria berhasil.]

## 2. Di luar cakupan
[Yang sengaja tidak dikerjakan.]

## 3. Pilihan yang ditimbang
| Pilihan | Kelebihan | Kekurangan | Dipilih? |
|---|---|---|---|
| [...] | [...] | [...] | [ya/tidak] |

## 4. Rancangan
[Komponen yang berubah, alur data, dan antarmuka (fungsi/API/perintah). Diagram Mermaid.]

```mermaid
sequenceDiagram
  participant P as Pengguna
  participant A as Aplikasi
  participant D as Basis data
  P->>A: [aksi]
  A->>D: [query]
  D-->>A: [hasil]
  A-->>P: [tampilan]
```

## 5. Data dan migrasi
[Tabel/kolom baru, migrasi, dampak ke data lama, rencana kembali (rollback).]

## 6. Pengujian
[Tes unit, integrasi, e2e; tes pengaman yang dibuktikan dengan mutasi.]

## 7. Risiko dan pemantauan
[Apa yang bisa salah di produksi dan sinyal apa yang dipantau.]
