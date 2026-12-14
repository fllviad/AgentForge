# Engineering Overview - <nama aplikasi>

> Dokumen ini adalah gambaran proyek untuk DEVELOPER dan ENGINEER (manusia): apa sistemnya, bagaimana disusun, dan
> keputusan teknis pentingnya. Disusun agent dari dokumen proyek (`docs/PROJECT.md`, `ARCHITECTURE.md`,
> `docs/DATABASE.md`, `docs/CODE.md`, `APP_FLOW.md`), bukan sumber kebenaran baru. Diekspor ke PDF dengan
> `tools/buat_pdf.py` saat rilis minor/mayor. Templat AgentForge (modul dokumentasi-dan-laporan bagian 29 F).

Versi aplikasi: [x.y.z] | Tanggal: [YYYY-MM-DD] | Versi kit: AgentForge [x.y.z]

## 1. Ringkasan
[Dua sampai empat kalimat: masalah yang diselesaikan, siapa penggunanya, bentuk aplikasinya.]

## 2. Arsitektur
[Komponen utama dan hubungannya. Diagram wajib, ditulis dengan Mermaid.]

```mermaid
flowchart LR
  Pengguna --> Antarmuka[Antarmuka]
  Antarmuka --> Layanan[Layanan / API]
  Layanan --> DB[(Basis data)]
```

## 3. Teknologi
| Lapisan | Teknologi | Versi | Alasan singkat |
|---|---|---|---|
| [mis. Antarmuka] | [...] | [...] | [...] |

## 4. Struktur repo
[Folder penting dan isinya, satu baris per folder.]

## 5. Alur utama
[Satu diagram alur (Mermaid) untuk alur terpenting dari `APP_FLOW.md`.]

## 6. Data
[Entitas utama, invarian penting, cara migrasi; rujuk `docs/DATABASE.md`.]

## 7. Keputusan teknis penting
| Keputusan | Alasan | Konsekuensi | Rujukan (ADR/task) |
|---|---|---|---|
| [...] | [...] | [...] | [...] |

## 8. Risiko dan batasan yang diketahui
[Dari "Daftar Risiko" di `docs/PROJECT.md`.]
