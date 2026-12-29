#!/usr/bin/env python3
"""CI & local pre-push verifier for Emerald Canopy (demo/index.html).

Checks:
1. Inline <script> syntax passes `node --check`.
2. No bare function calls referencing dropped/undefined helpers (guards ERR-059).
3. Every `assets/...` path referenced in demo/index.html exists on disk.
4. No tracked asset under demo/, art/, scripts/, or project handover/ exceeds 50 MB
   and no text file contains common API key / token prefixes.
"""
from __future__ import annotations

import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
DEMO_HTML = ROOT / "demo" / "index.html"
DEMO_DIR = ROOT / "demo"

BUILTINS = {
    "if", "for", "while", "switch", "catch", "return", "typeof", "new",
    "Math", "Object", "Array", "Map", "Set", "Image", "Promise", "String",
    "Number", "parseFloat", "parseInt", "requestAnimationFrame", "setTimeout",
    "console", "document", "window", "performance", "AudioContext",
    "webkitAudioContext", "Boolean", "isNaN", "isFinite",
}
SECRET_RE = re.compile(r"(AIza[0-9A-Za-z_-]{20,}|sk-[0-9A-Za-z]{20,}|ghp_[0-9A-Za-z]{20,}|gho_[0-9A-Za-z]{20,})")
SCAN_DIRS = ["demo", "art", "project handover", "scripts"]
TEXT_EXTS = {".html", ".js", ".json", ".md", ".txt", ".py", ".yml", ".yaml"}


def fail(msg: str) -> None:
    print(f"FAIL: {msg}", file=sys.stderr)
    sys.exit(1)


def main() -> None:
    if not DEMO_HTML.exists():
        fail(f"Missing {DEMO_HTML}")
    html = DEMO_HTML.read_text(encoding="utf-8")

    # 1. Extract inline script (skipping external/empty scripts)
    scripts = re.findall(r"<script(?:\s+[^>]*)?>(.*?)</script>", html, flags=re.S)
    if not scripts:
        fail("No <script> block found in demo/index.html")
    js = max(scripts, key=len)

    node = shutil.which("node")
    if node:
        with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=False) as tf:
            tf.write(js)
            tmp_path = pathlib.Path(tf.name)
        try:
            proc = subprocess.run([node, "--check", str(tmp_path)], capture_output=True, text=True)
            if proc.returncode != 0:
                fail(f"node --check failed:\n{proc.stderr}")
        finally:
            tmp_path.unlink(missing_ok=True)
        print("OK: node --check passed")
    else:
        print("WARN: node not found on PATH; skipping node --check")

    # 2. Strip comments & string literals before bare-function-call audit
    js_nocomments = re.sub(r"//.*?$|/\*.*?\*/", "", js, flags=re.M | re.S)
    js_code = re.sub(r"`(?:\\.|[^`\\])*`|\"(?:\\.|[^\"\\])*\"|'(?:\\.|[^'\\])*'", "''", js_nocomments)
    defs = set(re.findall(r"\bfunction\s+([A-Za-z_]\w*)\s*\(", js_code))
    defs |= set(re.findall(r"\b(?:const|let|var)\s+([A-Za-z_]\w*)\s*=", js_code))
    defs |= set(re.findall(r"\b(?:function\s+\w+\s*\(([^)]*)\))", js_code))
    # Add parameter names of functions/arrows inside js_code
    for params in re.findall(r"\(([^()]*)\)\s*=>", js_code):
        for p in params.split(","):
            name = p.split("=")[0].strip().lstrip(".")
            if re.fullmatch(r"[A-Za-z_]\w*", name):
                defs.add(name)
    for params in re.findall(r"\bfunction\s*\w*\s*\(([^()]*)\)", js_code):
        for p in params.split(","):
            name = p.split("=")[0].strip().lstrip(".")
            if re.fullmatch(r"[A-Za-z_]\w*", name):
                defs.add(name)
    # Remove function declarations/method names from call match
    calls = set(re.findall(r"(?<![.\w$])([A-Za-z_]\w*)\s*\(", js_code))
    missing_calls = sorted(c for c in calls if c not in defs and c not in BUILTINS)
    if missing_calls:
        fail(f"Potentially undefined bare function calls: {missing_calls}")
    print("OK: bare-function-call audit passed (0 undefined calls)")

    # 3. Verify every literal assets/... path referenced in demo/index.html exists
    asset_refs = sorted(set(re.findall(r"['\"](assets/[^'\"$]+?\.(?:png|jpg|jpeg|webp|svg|json|mp3|wav|ogg))['\"]", html)))
    missing_assets = [ref for ref in asset_refs if not (DEMO_DIR / ref).exists()]
    if missing_assets:
        fail(f"Missing referenced demo assets: {missing_assets}")
    print(f"OK: all {len(asset_refs)} referenced demo/assets files exist")

    # 4. File size (< 50 MB) & secret pattern scan
    oversized = []
    secret_hits = []
    for rel in SCAN_DIRS:
        base = ROOT / rel
        if not base.exists():
            continue
        for fp in base.rglob("*"):
            if not fp.is_file():
                continue
            if fp.stat().st_size > 50 * 1024 * 1024:
                oversized.append(str(fp.relative_to(ROOT)))
            if fp.suffix.lower() in TEXT_EXTS:
                txt = fp.read_text(encoding="utf-8", errors="ignore")
                if SECRET_RE.search(txt):
                    secret_hits.append(str(fp.relative_to(ROOT)))
    if oversized:
        fail(f"Files exceed 50 MB: {oversized}")
    if secret_hits:
        fail(f"Possible secret/token patterns found in: {secret_hits}")
    print("OK: file-size (<50 MB) and secret scan passed")


if __name__ == "__main__":
    main()
