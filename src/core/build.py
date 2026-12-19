#!/usr/bin/env python3
# Сборка архивов MO2: Ost Core 0.1, AI Probe 1.5, Profiler 1.3 (запуск из src/: python3 -I core/build.py)
import os, zipfile, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILDS = [('core', 'Ost-Core-v0.1.1.zip'), ('probe', 'Ost-AI-Probe-v1.5.zip'), ('prof', 'Ost-Profiler-v1.3.zip')]
for mod, name in BUILDS:
    root = os.path.join(HERE, mod, 'mod')
    out = os.path.join(HERE, mod, name)
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        dirs = set()
        files = []
        for dp, dn, fn in os.walk(os.path.join(root, 'gamedata')):
            for f in fn:
                full = os.path.join(dp, f)
                rel = os.path.relpath(full, root).replace(os.sep, '/')
                files.append((rel, full))
                parts = rel.split('/')[:-1]
                for i in range(1, len(parts) + 1): dirs.add('/'.join(parts[:i]) + '/')
        for d in sorted(dirs): z.writestr(zipfile.ZipInfo(d), '')
        for rel, full in sorted(files): z.write(full, rel)
    print(out, os.path.getsize(out))
