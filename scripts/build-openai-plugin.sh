#!/usr/bin/env bash
# Build the ZIP uploaded to the OpenAI plugin dashboard (ChatGPT + Codex
# directory). Skills-only package: root plugin.json, skills/, assets/, license.
#
# OpenAI plugins have no slash commands, so each commands/<name>.md becomes the
# skill skills/source-command-<name>/SKILL.md. Those names match what OpenAI's
# own migration produced for the live v1.6.6 listing, so updates keep them.
#
# Usage:
#   scripts/build-openai-plugin.sh            # writes dist/conductor-openai-<VERSION>.zip
#
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_ROOT"

python3 scripts/validate_plugin.py

VERSION="$(tr -d '[:space:]' < VERSION)"
OUT="$REPO_ROOT/dist/conductor-openai-${VERSION}.zip"
STAGE="$(mktemp -d)"
trap 'rm -rf "$STAGE"' EXIT

cp plugin.json LICENSE.txt "$STAGE/"
# Only git-tracked files, so local .env files, venvs, and caches never ship.
git ls-files -z skills assets | tar --null -T - -cf - | tar -xf - -C "$STAGE"
leaked="$(cd "$STAGE" && find . -name '.env*' ! -name '*.example')"
if [ -n "$leaked" ]; then
  echo "Refusing to package environment files: $leaked" >&2
  exit 1
fi

for cmd in commands/*.md; do
  name="$(basename "$cmd" .md)"
  dest="$STAGE/skills/source-command-$name"
  mkdir -p "$dest"
  # Replace (or add) the frontmatter name — the validator guarantees line 1 is
  # the opening ---. Links move from commands/ to skills/<x>/, so
  # ../skills/conductor/... becomes ../conductor/...
  awk -v skill="source-command-$name" '
    NR == 1 { print; print "name: " skill; next }
    !closed && /^---$/ { closed = 1 }
    !closed && /^name:/ { next }
    { print }
  ' "$cmd" | sed -e 's#](\.\./skills/#](../#g' > "$dest/SKILL.md"
done

mkdir -p dist
rm -f "$OUT"
# plugin.json must sit at the ZIP root.
(cd "$STAGE" && zip -qr "$OUT" .)

echo "Built dist/$(basename "$OUT") ($(du -h "$OUT" | cut -f1))"
unzip -l "$OUT" | tail -1
