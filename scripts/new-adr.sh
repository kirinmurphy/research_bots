#!/usr/bin/env bash
# Create the next numbered Architecture Decision Record from the template.
# Usage: scripts/new-adr.sh "Use LibSQL for local trace storage"
set -euo pipefail

if [ $# -ne 1 ] || [ -z "$1" ]; then
  echo "Usage: $0 \"Decision title\"" >&2
  exit 1
fi

title="$1"
adr_dir="$(cd "$(dirname "$0")/.." && pwd)/docs/adr"
template="$adr_dir/template.md"

last=$(find "$adr_dir" -maxdepth 1 -name '[0-9][0-9][0-9][0-9]-*.md' -exec basename {} \; \
  | sort | tail -n 1 | cut -c1-4)
next=$(printf '%04d' $((10#${last:-0} + 1)))

slug=$(printf '%s' "$title" | tr '[:upper:]' '[:lower:]' | sed -E 's/[^a-z0-9]+/-/g; s/^-+|-+$//g')
target="$adr_dir/$next-$slug.md"

if [ -e "$target" ]; then
  echo "Refusing to overwrite $target" >&2
  exit 1
fi

# Escape characters sed treats specially in a replacement, so titles like "A/B" work.
sed_title=$(printf '%s' "$title" | sed 's/[\/&]/\\&/g')
sed -e "1s/.*/# $next. $sed_title/" \
    -e "s/^- Date: YYYY-MM-DD$/- Date: $(date +%F)/" \
    "$template" > "$target"

echo "$target"
echo "Next: fill it in and add a row to the index in docs/adr/README.md."
