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
for fn in ['tracePixel', 'boxDE', 'calcNormal', 'softShadow', 'calcAO']:
    m = re.search(r'function ' + fn + r'\b.*?(?=\nfunction |\Z)', s, re.S)
    if not m:
        print('NOT FOUND', fn)
        continue
    print('=== IR OPS of', fn, '===')
    lines = m.group(0).splitlines()
    prev = ''
    for i, ln in enumerate(lines):
        if any(k in ln for k in ('NEG', 'BUILTIN', 'CALL', 'CMP_BRANCH', 'DIV', 'MOD', 'CONCAT', 'MEM_COPY')):
            ctx = ' | '.join(lines[max(0,i-2):min(len(lines),i+2)])
            print(ctx)
PY
