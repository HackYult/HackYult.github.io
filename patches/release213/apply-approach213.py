"""Add ground-track approach cues and selected target synchronization."""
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
assert manifest['version'] == 212
import gzip, base64
files = json.loads(gzip.decompress(base64.b64decode('H4sIAAAAAAAC/60Zi27bRvJXNr62FOMVRVJvWZThS9ImQNIadXCHQxKgK3Ip8UKRLEnZVmX9+83MLilKluOgOCCRyd15z+zM7HB7VuR+R2RZngp/2Q6iIovFxhkNrP8WZxP26cx2B74/8oPxMAxdZzAedue2GPdcOQoGYykCaXfDcCBHc2cUjvr+SLi26A3nrj2QYj6Q3TPOPn2yOYN/Z9EqS/OSbSt2H3OZBLzE34/yvtyxME9XzLD28tCe63RBGuPic3L2Baj1ORsAMXlPxMJ14pdRmrAgF3dXGu91rUbLF8mtKHjIfQ5LieS5DCVQ9aXXNbeapNPlzOkBUeanSVEyYusdiNlCCjWuCcKwKGwR4KW1EvlXmSM5xjSJ7f0ku+ebSbbZeQSlgS4I5t4qyjz9Km/KTSw94x/DfghmMy7urThK5L+joFx6jjWC97lcRMm1KJctE95E7reAbLbhQ27zD7BsXb976ZoV1VV6Kz+mANJ2hgBlaoJqqVqpgc4fwZw7j4DgvT08AMIVp4tLSokWsd9VthyDLcdoy1yW6zxRxqyc5zqcuW5t6Xztl2neytO0NLflMiosfPTw5wJ/LD8WRfE+KkpLBEHLKDZJuZRl5Lcr54CPDVPBRkki87cfP7z3jOl8XZYQFOUmk97nM/X2+YwFohTt26hYi7hdRH9JZ+QwkUeiHYu5jAHyQ5REK9hgac4gwkQSsIoT04fj89ns89p1HXfaUXRn07kiXEZlDCQHs6vr699/u3r1lr1+d3P9/uo/ADmbBtGtAtsfstlUhSe7I49/PhsPbJByKaPFsoTXoYuveRqjEtFqAS8H0t5U5tgLGcaIW8k6YaIEqdaB5CxfJ3diw5mI8iKTEhRD5WK1DUpNO0qY2ZTIz34XpWR1xLNpIWPpl0qFIk4zCefyUJzXsvBlUrL8EFMki5gYpBme1Jlr9T+vbXtuTzt6Re8wxUIGs65lnwaBnSeQZ73HOB1FcMam6brM1lp4FA9kh221Cg9K42mm/aizDmxk9eJiHQUC1CG34XoHHDozLihqleUobq0/1zLf3BBjCG1DbUGMEiAZ7iTcpwPDfqkQUNhvwGtdanCVuZ6Gr1RDhOrEdiH7dRvZr1gB+lIGHlHM0gJ0HlqFWGWxxDS4ljxJ7zjEEWZgK/JFem50jHPfUiFGLy3fSvMIchfgXhLMw4NhmOZFM8M+kbMbJuWVMJYK7P07iqEyeibyQv4cp6Js7W1s3Yp4LU1KTYolWfLX9WoucysqfoaDXsoqgeOeeUn5NE/XkO1VysbljmObLx373GBh2VlFiTEx4PjbTs/Yk87SKCm9upBVVGFR5r7MSrSZNs57mSzKZWOBkn1dTyqXWyXQeZUCgaR84Xkk38lN2mpiK8kP0Uk+8/S22lTRA8m2fA0+AZ954GJK2l8gRKomoWoKQjGUTjAfdB0f/jhuf+C6YhyOgmDe9SEeQzEKhD3vdrui5zh2V4a93mgArYMzdHr+cExNQW8AZbw3GGLgLWQ5aZnerLUtStCHF5uilCvwfiZ9HkjwMJQSyUWeR+BXfifBUzLnUBugNOCpvIIm4FZOVJBc6WUoGrTMZXIb5WmyAnWdsa2hIFt9hbdLq7HL79I8DqrQLvDBz0VY8jDeRMkC4r6Mws3O5BBhyQR/PqQBCOTHcEom9KsXUKiYdDqWSW21DhQ1+YGpFUo7UBJWVnfEQDiOEL4z7vvB0B3Yzjzodt3BcNh3bdn1Rz0xGvpu6LpuOOgF3cFcBANX9MeDbjCXAVm9D41Y32mU5z+my+7sal2mWRSncDBFDs5gUGj9aQd2qGxRFYYEjwK1BfVbBQiGOV0XWkouagfgELu9hO4QbAZAN0BQv7H5esHKlPnrPMdSoZcbpfRJeo1ShQSr10riBtFqa0+VcvU0Q8SCQejUlUZjW+xNshALSXt+CmSKLE1IYFGbZpUit5SFaRyndywqLaoDYKRfxApiVFXUMl1DGYa8AL1RXJANf9j6FkYytIDQAXqeZ/zztzfvfv3FuCziKJCQnAE0htwcrVzHMbhxFcUyx/YFVlhLdRsslmHJOuyc5ZQI2Y+mwUNLKNCPCvfhweZtx7Y5/TfPjdP2TOS6zKEFQrZgzldgtBzqdINrbTpId8ZOdwTTKMEiGgVAAtRty0TMYxlQJFStlr+U/td5eg8rP2wzS4NcGrQuAyI3A2vjMltUdruXRV2EH/Mik34PNwI85nWzBGcpr+jmqICO6es3+KFuUXIr8/JbzBTEdVQ+ZvmOtliGe6BcdKzc72B3tX7EFR1ywDOhegXvUHngFXdW4h5bQ3iiEgfPKA1iXgHFHXVyB9yu92IcsSMB/x4/Qj1m+MO2CmikHsDZBuIQz6/hif2VJtLgmYXL+AwXGKvHLdsxd4d4hUyg5SDEG3iMIIVH5QZRi/0rtxzuWH3A75u7v5WkyBaYTMStrM4rg14khGPwTD7yRRzNsfDi4amemU/HKKjC6zD3oIRkdxIvhqqkZaPtP6r70QBS84DSM9RzzQ/yRTOhGg8PRxtVvjP0DRRQX/iWKlkPD6EFJayAlgkagByOwps8x37wDTYncOOWsjoWkNoKTKw6Jxr6VgnUfOu40iLZRNxGC4GSgCqHxF9RjaPcuRJ4P9EsqiaazWWY5piG4XoCSVZxLBosn9Bda8igQEGjp5P4W7XptRoNXGhpFPPH7sA+h//0cKHRVaMIJXhdtIy3jdpEV4ghM85vIA0mi9YJPqYFUXoDIpetLjdsA9Ksunh8rOTfybiQpyS90p7yDiTddKyu3RuZJ4W7qSpVXfBqEZPWKdomtaq1KNXVvNnHPRquYH+RrOP4xJDmX5G8wxXoCRncVG/h9cSgZiHTlSzzDd4U1Kzmc1K13QHzmB5VQP1yRuiE4+nN8ayFYXvfuEN6rGsysmgUMjBZmvxC1mPQ3bJQgLnZwwN7ATsLWr+hG+6M9U1Y12ZlLz5V2x9z4X/lrA4SfLwt8JfyGj5gQv1iSUjkm9bRrcE0q+YJbUZ2VroGeQQ12mOtAz6svWdkspdokQYOnIM7kaONDmV/qWzmp0WLyJoNHOoAnsIoouQxhipFXqWgkoLjaCGG1bZS95Fs0HmXhKVlbMhEZEzoRtBwTdZqo0FknRHfPVQDvX1M+ohCDPlIzc2ARm1sDAEl2ow5OiwqbvcAiDFq+fcgHD2FKeRrYNBSZmtIgUqjDiBigz+tmhCqxOOiSX1TU9+A7IfU90T2pNvsgOeT1FGje9CGKFKjdw4Hhf30E+gzVauKUFsvbypgaE4R1laLGnaeQulZIbBt7u23vedssyOOu717aDoDuyp223jwqmClZP4oKPCWg9nyGwFLNJsxECVzOq1ejT17hG0N7aHTDHKsqV6NesnaFa7mBOWotc8QJCYeL2c8sEZ9u8cmx8ezkPA3KDDglZZk0g4FZx1u9aX9OOIqQcDQFM1T1rYG+FaRnTG7+Tr12IAWGrxmzD2KVxGnZEsEUs/nNYWXlbUOYtDP06LQGOq5ifFkSmj4ROnzidhxRe/pTNe0x7aJ0ogknQ23KtQ4uY7vMRFyhxXhOOvvJyY0hODgAJqOqHloI+G/UBOMipFhNLx6KBRIqQYae4A0DLGv8bStp+CmS9YowG1axzxgsBUrliCiwSbKUAplpgU7xFN7bb1X4c/lBlyhp61A5xFGBZgJnIMt4aq5TONAaVTp90rfZDPAres94GlVzplqdcS8aJHaJohINoNodtmlkt1oYjakOEKt5EEotaRNZGAiQg0Myj2GAkxD3eji9wDapVZDDxPPSlmUxYkeA9et1alOA3d0Q5HADXuC72gNvQ2dJ96lGgBqpVNAg+Y3IZ/9rmR1nup/kIoux9626i0m1FfwRiWf2FynRnhqnLPJyOa3xaTd41S7YBOz/MTe1WR9b9tMqgBBsTBpOwO4qZPViTgaegKXd8REQ7QM2ruLEl2tOdQNNWXHYUMCei9V5NOsIgxxRI9DjFsZpz7ck6D9XM3T2OA4itrWE8vV469bZuMLlTKxJf9ci7i1su6527PNi6PVDXeG6tOT3ki/tg6pbi3LCg8M6NQG7PbHuz1T635GLJ4lRobt2t9EVQI+K8qoSYVjUFIgm7XpKYFBaqVctS5koU91G4Jf4C2IKXp7Y6NPVD9O8w2aRCvMqnbRp5djb4gT3mjoE0iZvVE6NWbKKu9Nevv42R3Zrz7ogsbG5yO3b06/7TH8ytkzCXyqsBoT9Ln3rE3JpIcM5nuZVb2adRvBBNdDf9naF4IGNO/aoFuvb/IOJaBOk/Ax3rY6T+7eHA0CsFzl9u8h03Xs02Rsu07xnaNoSVI1ZQrSu4TBSrTCBgYiB0M2XUN1W6RtQcaCQwzRA1deOMbQYQVqMkzZvtjHxrPRXCeqMl9LNHwdxM/jQrpyKfz35v5+5AOX99Uxopr/PSRCjkT8KtlB/O5OSUGWrTL7z82J/VE+fzQsN2qXVB9DYYv5IsNvCAW0JWD8KADBqrEDlM5yCR5iEofAeEqvrtEvJFS+zmhEsZ+AGFzgTOLwCOtBvgdFyNGF42hsMOm5/PiuPnFtletZXSbou8Bk20iT1phv0Mxg5+q7iJrtKL/vsVFPFCCabKsPKj7gqEGCud1xHDvhA+GIOxGV7MCyFvipTHEUaKn5iwV3m7iFdPnRHOaRk7Vox8MSflw3juEqU3A0hfm3BdvPwJ6VrObYG7vOE9KBFzl5UaW/R/MvD01/4dOUpr4veX33/2DY77WqPiJnX3b/A/K5A4vFIwAA')))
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
manifest.update(version=213, landingPresentation=213, flightDeskRevision=213)
release = json.dumps(manifest) + '\n'
manifest_path.write_text(release)
Path('data/render-release.json').write_text(release)
subprocess.run([sys.executable, 'scripts/version-runtime.py'], check=True)
subprocess.run(['node','--test','tests/approach-trend213.test.mjs','tests/walkaround212.test.mjs','tests/free-flight211.test.mjs','tests/terminal-envelope210.test.mjs','tests/source-terminal-finish199.test.js','tests/runway-brakes208.test.mjs','tests/nose-control207.test.mjs','tests/manual-axes206.test.mjs','tests/gear-view205.test.mjs','tests/dreamliner-trucks203.test.mjs','tests/airframe-approach202.test.mjs'], cwd=dist, check=True)
changed = [*(dist / name for name in files), manifest_path]
names = {str(p.relative_to(dist)) for p in changed}
source = dist/'sources/game-source.zip'
tmp = source.with_suffix('.213.zip')
with zipfile.ZipFile(source) as old, zipfile.ZipFile(tmp,'w',compression=zipfile.ZIP_DEFLATED) as new:
    for item in old.infolist():
        if item.filename not in names:
            new.writestr(item, old.read(item.filename))
    for path in changed:
        new.write(path, str(path.relative_to(dist)))
tmp.replace(source)
