import math
import pathlib
import re

P = pathlib.Path(r'D:/67/axiom-forge/src/render.ax')
old = P.read_text(encoding='utf-8')

header_end = old.index('// ── Global scene parameters')
tail_start = old.index('// ── Mandelbrot deep zoom renderer')
mandel_block_start = old.index('function mandelRow(int row)')
mandel_block_end = old.index('// ── Three-body') if '// ── Three-body' in old else old.index('function pendulumDeriv(')
# Extract pendulum & butterfly block
pend_start = old.index('function pendulumDeriv(')
pend_end = old.index('function applyBoxPreset(') if 'function applyBoxPreset(' in old else old.index('function renderMandelboxPreset(')

core = (pathlib.Path(__file__).parent / 'core_template.ax').read_text(encoding='utf-8')
mandel_raw = old[mandel_block_start:mandel_block_end]
pend_raw = old[pend_start:pend_end]

# Clean negative float literals in mandel & pendulum blocks so fsin/fcos-based row workers stay JIT-compiled
mandel_raw = mandel_raw.replace('double px = ((x as double) / (gW as double) - 0.5) * 3.6;', 'double px = ((x as double) / (gW as double) - 0.5) * 3.6;')
mandel_raw = mandel_raw.replace('py = (0.5 - (row as double) / (gH as double)) * 2.4;', 'py = (0.5 - (row as double) / (gH as double)) * 2.4;')
mandel_raw = mandel_raw.replace('double mx = 1.05 * fcos(ang);\n                double my = 1.05 * fsin(ang);',
                                'double mx = 1.05 * fcos(ang);\n                double my = 1.05 * fsin(ang);')
mandel_raw = mandel_raw.replace('double rC = 0.08; double gC = 0.08; double bC = 0.12;', 'double rC = 0.08; double gC = 0.08; double bC = 0.12;')
# mandelRow interior uses 0.04 etc (positive). Replace any -0.0X unary constants:
mandel_raw = re.sub(r'(?<![A-Za-z0-9_.)])-(\d+\.\d+)', r'(0.0 - \1)', mandel_raw)

pend_raw = pend_raw.replace('double a1 = (-3.0', 'double a1 = ((0.0 - 3.0)')
pend_raw = pend_raw.replace('double ay1 = -fcos(a[0]);', 'double ay1 = 0.0 - fcos(a[0]);')
pend_raw = pend_raw.replace('double by1 = -fcos(b[0]);', 'double by1 = 0.0 - fcos(b[0]);')
pend_raw = pend_raw.replace('fx = -0.28', 'fx = (0.0 - 0.28)')
pend_raw = pend_raw.replace('fy = -0.28', 'fy = (0.0 - 0.28)')

# Butterfly JSON writer also wants to output orbit PNG? We render 2D butterfly preview image in Axiom directly!
extra = (pathlib.Path(__file__).parent / 'extra_funcs.ax').read_text(encoding='utf-8')

preset_main = (pathlib.Path(__file__).parent / 'main_template.ax').read_text(encoding='utf-8')

full = core + mandel_raw + '\n' + pend_raw + '\n' + extra + '\n' + preset_main
# Verify no unary minus on non-numeric tokens outside comments
bad = []
for i, ln in enumerate(full.splitlines(), 1):
    code = ln.split('//')[0]
    for mm in re.finditer(r'(?<![A-Za-z0-9_.)\]])-(?=[A-Za-z_(0-9])', code):
        # ignore 0x negative hex if any
        bad.append((i, ln.strip()))
        break
P.write_text(full, encoding='utf-8', newline='\n')
print(f'Wrote {P}: {len(full)} bytes, {len(full.splitlines())} lines')
print(f'Unary minus warnings: {len(bad)}')
for b in bad[:30]:
    print('  ', b)
