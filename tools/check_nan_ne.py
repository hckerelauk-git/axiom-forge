import subprocess
out = subprocess.run(['./build/bin/acvm', 'run', 'nan_probe.ax', '-O2'], capture_output=True, text=True)
print('RC:', out.returncode, 'OUT:', repr(out.stdout), 'ERR:', repr(out.stderr[:300]))
out2 = subprocess.run(['./build/bin/acvm', 'ir', 'nan_probe.ax', '-O2'], capture_output=True, text=True)
print(out2.stdout)
