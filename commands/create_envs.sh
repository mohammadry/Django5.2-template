#!/usr/bin/env bash
# Creates the real `.env` files from the `.env.sample` files in envs/.
# Existing `.env` files are never overwritten.
#
#   ./commands/create_envs.sh          # dev (default)
#   ./commands/create_envs.sh prod
#   ./commands/create_envs.sh all
set -euo pipefail
cd "$(dirname "$0")/.."

mode="${1:-dev}"
case "$mode" in
  dev|prod) modes=("$mode") ;;
  all)      modes=(dev prod) ;;
  *) echo "Usage: $0 [dev|prod|all]" >&2; exit 1 ;;
esac

for m in "${modes[@]}"; do
  echo "Creating env files for $m"
  for sample in envs/"$m"/*/.env.sample; do
    target="${sample%.sample}"
    if [ -e "$target" ]; then
      echo "  exists, skipped: $target"
    else
      cp "$sample" "$target"
      echo "  created:         $target"
    fi
  done
done
