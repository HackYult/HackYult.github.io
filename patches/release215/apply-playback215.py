"""Add runway-relative crosswind practice and touchdown playback controls."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import zipfile

dist = Path('dist')
manifest_path = dist / 'data/render-release.json'
manifest = json.loads(manifest_path.read_text())
assert manifest['version'] == 214
import gzip, base64
files = json.loads(gzip.decompress(base64.b64decode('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')))
outputs = {}
for name, (expected, edits) in files.items():
    path = dist / name
    if expected:
        baseline = re.sub(r'(?<=\.js)\?v=[0-9.]+', '', path.read_text())
        assert hashlib.sha256(baseline.encode()).hexdigest() == expected, name
        lines = baseline.splitlines(True)
        for start, end, replacement in reversed(edits):
            lines[start:end] = [replacement]
        outputs[name] = ''.join(lines)
    else:
        outputs[name] = edits
for name, text in outputs.items():
    (dist / name).write_text(text)
manifest.update(version=215, approachPracticeRevision=215, flightDeskRevision=215)
release = json.dumps(manifest) + '\n'
manifest_path.write_text(release)
Path('data/render-release.json').write_text(release)
subprocess.run([sys.executable, 'scripts/version-runtime.py'], check=True)
subprocess.run(['node','--test','tests/practice-playback215.test.mjs','tests/approach-practice214.test.mjs','tests/approach-trend213.test.mjs','tests/walkaround212.test.mjs','tests/free-flight211.test.mjs','tests/terminal-envelope210.test.mjs','tests/source-terminal-finish199.test.js','tests/runway-brakes208.test.mjs','tests/nose-control207.test.mjs','tests/manual-axes206.test.mjs','tests/gear-view205.test.mjs','tests/dreamliner-trucks203.test.mjs','tests/airframe-approach202.test.mjs'], cwd=dist, check=True)
changed = [*(dist / name for name in files), manifest_path]
names = {str(p.relative_to(dist)) for p in changed}
source = dist/'sources/game-source.zip'
tmp = source.with_suffix('.215.zip')
with zipfile.ZipFile(source) as old, zipfile.ZipFile(tmp,'w',compression=zipfile.ZIP_DEFLATED) as new:
    for item in old.infolist():
        if item.filename not in names:
            new.writestr(item, old.read(item.filename))
    for path in changed:
        new.write(path, str(path.relative_to(dist)))
tmp.replace(source)
