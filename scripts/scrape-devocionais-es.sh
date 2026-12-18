#!/usr/bin/env bash
# Descarrega todos os devocionais de scripts/egw-devocionais-es.tsv (em série).
#   bash scripts/scrape-devocionais-es.sh [pt_id …]
set -u
cd "$(dirname "$0")/.."
grep -v '^#' scripts/egw-devocionais-es.tsv | while IFS=$'\t' read -r pt id ab yr ti; do
  if [ $# -gt 0 ] && ! printf '%s\n' "$@" | grep -qx "$pt"; then continue; fi
  out="devocionais/$pt-es/es-v1.json"
  if [ -s "$out" ] && [ -z "${FORCE:-}" ]; then echo "[$pt-es] já existe"; continue; fi
  node scripts/scrape-egw-devotional.mjs "$id" "$pt-es" "$ab" "$yr" --lang=es --title="$ti" --out="$out" || echo "[$pt-es] FALHOU"
  sleep 2
done
