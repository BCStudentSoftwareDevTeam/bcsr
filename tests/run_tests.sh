#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."

case "${1:-all}" in
    all) shift || true ;;
    unit|integration) category="$1"; shift; set -- -m "$category" "$@" ;;
esac

exec python -m pytest "$@"
