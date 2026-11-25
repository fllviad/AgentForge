#!/bin/sh
# AgentForge 1.1 - peluncur hook lintas OS (Windows Git Bash, macOS, Linux).
# Pemakaian (dari .claude/settings.json):  sh "<proyek>/.claude/hooks/run_hook.sh" guard_bash.py
# Mencari Python 3.8+ yang BENAR-BENAR jalan: python3 -> python -> py (Windows launcher).
# Stub Microsoft Store "python3" yang gagal dilewati karena diuji dengan -c dulu.
# Tidak ada Python = perintah DITAHAN (exit 2, fail-closed), bukan diloloskan diam-diam.
# stdin (JSON dari Claude Code) diteruskan apa adanya lewat exec.

DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
SKRIP="$1"
if [ -z "$SKRIP" ] || [ ! -f "$DIR/$SKRIP" ]; then
  echo "PAGAR AgentForge: skrip hook '$SKRIP' tidak ditemukan di $DIR; perintah ditahan. Lapor ke User." >&2
  exit 2
fi
for c in python3 python py; do
  if command -v "$c" >/dev/null 2>&1 && \
     "$c" -c "import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)" >/dev/null 2>&1; then
    exec "$c" "$DIR/$SKRIP"
  fi
done
echo "PAGAR AgentForge: Python 3.8+ tidak ditemukan (python3/python/py). Perintah ditahan sampai Python terpasang. Lapor ke User." >&2
exit 2
