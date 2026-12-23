#!/bin/bash
# Fails if any secret value from .env appears in a file git would commit.
cd "$(dirname "$0")/.." || exit 1
bad=0
while IFS='=' read -r k v; do
  k=$(printf '%s' "$k" | tr a-z A-Z)
  case "$k" in *KEY|*NUMBER|*TOKEN|*SECRET) ;; *) continue;; esac
  v=$(printf '%s' "$v" | tr -d "\"'\r"); [ ${#v} -ge 6 ] || continue
  case "$k" in *NUMBER) v=$(printf '%s' "$v" | tr -cd 0-9 | tail -c 10);; esac
  if git grep -qF --untracked --exclude-standard -e "$v" 2>/dev/null || git grep -qF --cached -e "$v" 2>/dev/null; then echo "SECRET FOUND: $k"; bad=1; fi
done < .env
git ls-files --cached --others --exclude-standard | grep -E '\.pdf$|PROMPT\.md$|^\.env$' && { echo "PRIVATE FILE WOULD BE COMMITTED"; bad=1; }
[ $bad = 0 ] && echo "clean: no secrets or private files"; exit $bad
