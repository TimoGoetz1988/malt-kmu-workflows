#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
export PATH="${PATH}:/opt/homebrew/bin"

if [[ -f requirements.txt ]]; then
  python3 -m pip install -q -r requirements.txt 2>/dev/null || true
  python3 -m pip install -q -e . 2>/dev/null || true
fi
make test
echo "local CI (malt-kmu-workflows make test): OK"