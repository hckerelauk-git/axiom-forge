import json, pathlib, hashlib, struct, zlib

times = {}
hashes = {}
files = {}
notes = {}
for t in ['o0', 'o3', 'jit', 'jitc2']:
    d = pathlib.Path('bdl') / ('bench-' + t)
    png = (d / f'bench_{t}.png').read_bytes()
    meta = json.loads((d / f'bench_{t}.json').read_text())
    W = struct.unpack('>I', png[16:20])[0]
    H = struct.unpack('>I', png[20:24])[0]
    pos = 8
    idat = b''
    while pos < len(png):
        ln = struct.unpack('>I', png[pos:pos+4])[0]
        typ = png[pos+4:pos+8]
        if typ == b'IDAT':
            idat += png[pos+8:pos+8+ln]
        pos += 12 + ln
    raw = zlib.decompress(idat)
    out = bytearray(W * H * 3)
    for y in range(H):
        for x in range(W * 3):
            left = out[y * W * 3 + x - 3] if x >= 3 else 0
            out[y * W * 3 + x] = (raw[y * (W * 3 + 1) + 1 + x] + left) & 255
    times[t] = meta['ms']
    hashes[t] = hashlib.sha256(bytes(out)).hexdigest()
    files[t] = hashlib.sha256(png).hexdigest()
    log = (d / 'run.log').read_text(errors='replace')
    notes[t] = [l for l in log.splitlines() if 'jit:' in l][:4]

report = {
    'width': W, 'height': H, 'spp': meta['spp'],
    'times_ms': times, 'pixel_sha256': hashes, 'file_sha256': files,
    'pixel_identical_all_tiers': len(set(hashes.values())) == 1,
    'file_identical_all_tiers': len(set(files.values())) == 1,
    'speedup_jit_vs_o0': times['o0'] / max(times['jit'], 1e-9),
    'speedup_jit_vs_o3': times['o3'] / max(times['jit'], 1e-9),
    'jit_notes': notes['jit'],
}
pathlib.Path('tier_report.json').write_text(json.dumps(report, indent=2))
print(json.dumps(report, indent=2))
