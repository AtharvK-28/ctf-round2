#!/usr/bin/env bash
# Usage: tools/save.sh <category> <challenge> <script> [note]
# Copies script into challenges/<category>/<challenge>/ and commits it.
# Edit the note honestly: say if the script came from an AI chat and what you changed.
set -e
cat="$1"; ch="$2"; src="$3"; note="${4:-add script}"
[ -z "$cat" ] || [ -z "$ch" ] || [ -z "$src" ] && { echo "usage: $0 <category> <challenge> <script> [note]"; exit 1; }
d="challenges/$cat/$ch"; mkdir -p "$d"
cp "$src" "$d/" 2>/dev/null || true
[ -f "$d/notes.md" ] || cp challenges/TEMPLATE_notes.md "$d/notes.md"
git add -A && git commit -m "$cat/$ch: $note"
