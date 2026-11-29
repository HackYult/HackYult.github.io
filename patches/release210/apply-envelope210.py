"""Refine Chek Lap Kok and Beijing T3 exteriors and correct glazing orientation."""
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
assert manifest['version'] == 209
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
manifest.update(version=210, terminalFinishRevision=210)
release = json.dumps(manifest) + '\n'
manifest_path.write_text(release)
Path('data/render-release.json').write_text(release)
subprocess.run([sys.executable, 'scripts/version-runtime.py'], check=True)
subprocess.run(['node','--test','tests/terminal-envelope210.test.mjs','tests/source-terminal-finish199.test.js','tests/runway-brakes208.test.mjs','tests/nose-control207.test.mjs','tests/manual-axes206.test.mjs','tests/gear-view205.test.mjs','tests/dreamliner-trucks203.test.mjs','tests/airframe-approach202.test.mjs'], cwd=dist, check=True)
changed = [*(dist / name for name in files), manifest_path]
names = {str(p.relative_to(dist)) for p in changed}
source = dist/'sources/game-source.zip'
tmp = source.with_suffix('.210.zip')
with zipfile.ZipFile(source) as old, zipfile.ZipFile(tmp,'w',compression=zipfile.ZIP_DEFLATED) as new:
    for item in old.infolist():
        if item.filename not in names:
            new.writestr(item, old.read(item.filename))
    for path in changed:
        new.write(path, str(path.relative_to(dist)))
tmp.replace(source)
