---
trigger: always_on
description: 'IDENTITAS PROYEK (milik proyek, tidak pernah ditimpa kit): nama, platform utama, ringkasan, dan daftar modul aturan khusus proyek proyek-*.md.'
---
# IDENTITAS PROYEK
# Milik PROYEK (kelas PROYEK di `KIT_UPDATE.md`). Kit hanya menyediakan templat ini: isi saat bootstrap atau saat
# pembaruan kit pertama. `AGENTS.md` dan modul kit tidak memuat apa pun yang khusus proyek (AgentForge 1.2).

- Nama proyek: [NAMA PROYEK]
- Platform agent utama: [Claude Code / Antigravity]
- Ringkasan satu kalimat: [apa yang dibangun dan untuk siapa]
- Rincian (stack, status, versi kit, default branch, lokasi folder kit acuan): `docs/PROJECT.md`.

## Modul aturan khusus proyek

Aturan khusus proyek ditulis di `.agents/rules/proyek-<topik>.md`, bukan di `AGENTS.md` atau modul kit. Frontmatter
`trigger: always_on` bila wajib selalu dibaca, `model_decision` bila hanya untuk tugas tertentu. Isinya hal
yang tidak diatur kit; bila bentrok, kit menang (`AGENTS.md` 11). Pagar kit hanya dilonggarkan lewat `pagar_proyek.py`.
Tambahan teknis proyek lainnya: `.claude/hooks/pagar_proyek.py`, `.claude/hooks/test_pagar_proyek.py`,
`tools/daftar_rahasia_proyek.py`.

Claude Code memuat modul proyek `always_on` lewat baris import di bawah: satu baris per modul, di awal baris, tanpa
tanda kutip balik. Jalur import Claude Code dihitung RELATIF terhadap berkas ini (folder `.agents/rules/`), jadi
tulis nama berkasnya saja, contoh bentuknya: `@proyek-contoh.md` (BUKAN `@.agents/rules/...`). `tools/cek_kit.py`
memeriksa setiap baris import menunjuk berkas yang ada.

Daftar modul proyek:
- (belum ada)
