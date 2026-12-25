"""Redraws assets/tools.svg with extra logos. Run after build.py, which overwrites it.

Usage: python tools_panel.py <skill-folder>
"""
import base64
import json
import pathlib
import re
import sys
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, sys.argv[1])
import build  # noqa: E402  (the skill's panel builder)

cfg = json.loads((HERE / "profile.json").read_text(encoding="utf-8"))
NAMES = {"py": "Python", "ts": "TypeScript", "pytorch": "PyTorch", "tensorflow": "TensorFlow",
         "fastapi": "FastAPI", "react": "React", "aws": "AWS", "docker": "Docker", "mongodb": "MongoDB"}
EXTRA = {"claude-code": "Claude Code", "microsoft": "Microsoft", "langchain": "LangChain", "n8n": "n8n"}
W, PITCH, TILE = 1200, 75, 64


def image(data, x, y, size):
    return (f'<image x="{x}" y="{y}" width="{size}" height="{size}" '
            f'href="data:image/svg+xml;base64,{base64.b64encode(data).decode()}"/>')


items = cfg["tools"] + list(EXTRA)
x = (W - (len(items) * PITCH - (PITCH - TILE))) / 2
body = f'<text x="{W - 34}" y="44" class="in" font-size="15" fill="#9aa0c4" text-anchor="end">what I build with</text>'
for item in items:
    if item in EXTRA:
        body += f'<rect x="{x}" y="70" width="{TILE}" height="{TILE}" rx="15" fill="#242938"/>'
        body += image((HERE / "logos" / f"{item}.svg").read_bytes().replace(b'height="1em"', b'height="24"').replace(b'width="1em"', b'width="24"'), x + 12, 82, 40)
    else:
        req = urllib.request.Request(f"https://skillicons.dev/icons?i={item}", headers={"User-Agent": "github-profile-alive"})
        body += image(urllib.request.urlopen(req, timeout=30).read(), x, 70, TILE)
    x += PITCH

label = "Tools I use: " + ", ".join(NAMES.get(i, EXTRA.get(i, i)) for i in items)
(HERE / "assets/tools.svg").write_text(build.panel(W, 160, "~/tools", body, label, cfg["accent"]), encoding="utf-8")
readme = HERE / "README.md"
readme.write_text(re.sub(r'alt="Tools I use: [^"]*"', f'alt="{build.esc(label)}"', readme.read_text(encoding="utf-8")), encoding="utf-8")
print(label)
