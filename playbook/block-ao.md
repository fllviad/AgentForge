<!-- Pecahan playbook. Master utuh disimpan User di luar kit; jangan diedit di sini, buat ulang lewat tools/pecah_playbook.py --sumber <master>. -->

# BLOCK AO — PETA PENERAPAN PLAYBOOK KE AGENTFORGE_VER.CLAUDE (BARU)

Tabel ini menjawab "aturan playbook ini ditegakkan di mana?". Kolom *Penegakan* membedakan aturan yang dijaga **mesin** (hook, git hook, skrip) dari aturan yang dijaga **disiplin + review**.

| Blok playbook | Lokasi di AgentForge | Penegakan |
|---|---|---|
| 0.4, 0.6 (hierarki, progressive disclosure) | `AGENTS.md` indeks modul; modul 46 | Disiplin |
| A.3, AG.1 (sprint, Sprint 0) | modul `sprint-dan-siklus-task.md` (43B) + `siklus-task-dan-prioritas.md` (43C–43E), `TASKS.md` | Disiplin + gate Sprint 0 |
| B.4 (DoD adaptif) | `AGENTS.md` 23; HANDOVER_PROTOCOL 5.3 | Review |
| C, AH (arsitektur, matriks keputusan) | modul 46 (peta task → blok); `ARCHITECTURE.md` bagian 7 | Review |
| D (UI, aksesibilitas, headless) | modul `ui-desain-dan-visual.md` (20–27) | Disiplin + bukti screenshot |
| E–G, AN (backend, API, database, data bisnis) | `AGENTS.md` 15–16, 19E; modul 46 | Review + tes |
| H–I, F.3 (auth, keamanan, header) | modul 46 (baseline per task), Specialist Security | Review + pemindai |
| I.5 (rahasia) | `AGENTS.md` 19C–19D; `guard_files.py`, `guard_bash.py`, `tools/pindai_rahasia.py`, git hook `pre-commit` | **Mesin** |
| N, N.3 (rantai pasok) | `AGENTS.md` 14, 14B; modul 46D; hook menanyakan perintah penambah dependensi | Disiplin + review + pagar (ask) |
| O (pengujian) | `AGENTS.md` 23, 23B | Bukti tes |
| P (Git & push) | modul `git-dan-push.md` (32, 33, 36B); `guard_bash.py`; `tools/cek_gerbang_push.py`; git hook `pre-push`; skill `/gerbang-push` | **Mesin** + disiplin |
| V (UU PDP, PP 33/2026) | modul 46C; `ARCHITECTURE.md` bagian 4–5 | Review |
| Y (fitur LLM) | modul `fitur-ai-dalam-produk.md` (49) | Review + eval |
| AC, AE (risiko, izin agent) | `AGENTS.md` 7, 11, 12; `.claude/settings.json` | **Mesin** + disiplin |
| AF (peran agent) | modul `delegasi-dan-subagen.md` (43, 44); `.claude/agents/`; skill `/delegasi`, `/review-independen` | Disiplin + pembatasan alat subagen |
| AF.4 (handover, audit kembali) | HANDOVER_PROTOCOL 2; skill `/mulai-sesi`, `/tutup-sesi`, `/audit-kembali`; `.agents/prompts/` | Disiplin |
| AK (keamanan agent) | `AGENTS.md` 19F; modul `keamanan-agent-dan-konteks.md` (47) | Mesin (sebagian) + disiplin |
| AL (konteks) | modul 47B; `CLAUDE.md` < 200 baris | Disiplin |
| AM (Claude Code) | modul `platform-claude-code.md` (48); folder `.claude/` | **Mesin** |
| S.3 (runbook) | `templates/OPERATIONS.md` (opsional, Sprint Hardening; memuat kalender perawatan) | Disiplin |
| AP (siklus hidup & maintenance), M, K, U, T, W | modul `siklus-hidup-proyek.md` (50); `TASKS.md` Fase FM; skill `/mulai-sesi` langkah 10 | Disiplin + pengingat agent |

---

