#!/bin/sh
set -eu
exec python - "$0" "$@" <<'PY'
from pathlib import Path
import sys,subprocess
d=Path(sys.argv[1]).resolve().parent
src=Path(sys.argv[2]) if len(sys.argv)>2 else d.parent
dst=Path(sys.argv[3]) if len(sys.argv)>3 else d.parent/'restored'
subprocess.run([sys.executable,d/'delta.py','rollback',src,dst],check=True)
PY
