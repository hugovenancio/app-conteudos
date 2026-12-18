#!/usr/bin/env bash
# Descarrega todos os livros de scripts/egw-livros-es.tsv (em série).
#   bash scripts/scrape-livros-es.sh [pt_id …]   (sem argumentos: todos)
set -u
cd "$(dirname "$0")/.."
grep -v '^#' scripts/egw-livros-es.tsv | while IFS=$'\t' read -r pt id ab yr ti; do
  if [ $# -gt 0 ] && ! printf '%s\n' "$@" | grep -qx "$pt"; then continue; fi
  out="livros/$pt-es/es-v1.json"
  if [ -s "$out" ] && [ -z "${FORCE:-}" ]; then echo "[$pt-es] já existe"; continue; fi
  node scripts/scrape-egw-book.mjs "$id" "$pt-es" "$ab" "$yr" --lang=es --title="$ti" --out="$out" || echo "[$pt-es] FALHOU"
  sleep 2
done
