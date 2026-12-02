#!/usr/bin/env bash
# Run from a local clone; arguments are forwarded to the portable installer.
set -euo pipefail
script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
if ! command -v python3 >/dev/null 2>&1; then
  echo 'Python 3 is required. Alternatively, copy the four folders inside skills/ to your host skills directory.' >&2
  exit 127
fi
python3 -c 'import sys; sys.exit("Python 3.8+ is required" if sys.version_info < (3, 8) else 0)'
exec python3 "${script_dir}/scripts/install-skills.py" "$@"
