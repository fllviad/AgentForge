#!/usr/bin/env python3
"""Hook SessionStart, matcher "compact" (AgentForge 1.7.3): sesudah percakapan diringkas, ingatkan soal /clear.

Claude Code memasukkan stdout hook SessionStart ke konteks agent (code.claude.com/docs/en/hooks). Hanya satu baris,
ASCII, tidak membaca apa pun.
"""
print("AgentForge: percakapan ini baru diringkas otomatis. Bila tidak ada pekerjaan latar dan HANDOVER.md sudah "
      "diperbarui, tawarkan /clear ke User (HANDOVER_PROTOCOL 2.5).")
