#!/usr/bin/env bash
set -euo pipefail
cp repo/src/*.ax acvm/
cd acvm
export PATH="$RUNNER_TEMP/llvm-mingw-20261215-ucrt-x86_64/bin:$PATH"
ACVM="$(pwd)/build/bin/acvm.exe"
"$ACVM" ir render.ax -O3 > ir.txt 2>&1
python - <<'PY'
import re
s = open('ir.txt', encoding='utf-8', errors='replace').read()
m = re.search(r'function tracePixel\b.*?(?=\nfunction |\Z)', s, re.S)
lines = m.group(0).splitlines()
ops = {}
for ln in lines:
    mm = re.search(r'\d+\s+\S+\s+([A-Z_]+)(.*)$', ln)
    if mm:
        op, arg = mm.group(1), mm.group(2).strip()
        ops.setdefault(op, []).append((ln.strip(), arg))
for op, items in sorted(ops.items()):
    print(f'{op:24s} count={len(items):4d} sample={items[0][0][:100]}')
PY
