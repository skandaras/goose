#!/usr/bin/env python3
"""List desktop components whose code changed since their last Figma sync.

Reads distro/design-system.json. A component needs a Figma update when it has
never been synced, when its file changed after the recorded `syncedAt` commit,
or when it is a new file under components/ui/ that the manifest does not list.
Reports only; always exits 0 so upstream merges are never blocked.
"""

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "distro" / "design-system.json"
UI_DIR = "ui/desktop/src/components/ui"
SRC_DIR = ROOT / "ui/desktop/src"
GLYPHS = SRC_DIR / "distro/icons/glyphs.json"
LUCIDE_IMPORT = re.compile(r"import\s*\{([^}]*)\}\s*from\s*'lucide-react'")


def git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True)


def commit_exists(sha: str) -> bool:
    return git("cat-file", "-e", f"{sha}^{{commit}}").returncode == 0


def changed_since(path: str, sha: str) -> bool:
    return git("diff", "--quiet", sha, "HEAD", "--", path).returncode != 0


def lucide_without_glyph() -> list[str]:
    """Lucide icons the app imports that the glyph set does not cover yet."""
    aliases = json.loads(GLYPHS.read_text())["aliases"]
    names: set[str] = set()
    for file in SRC_DIR.rglob("*.ts*"):
        if ".test." in file.name:
            continue
        for match in LUCIDE_IMPORT.finditer(file.read_text()):
            for part in match.group(1).split(","):
                name = part.strip().removeprefix("type ").split(" as ")[0].strip()
                if name and name[0].isupper() and not name.startswith("Lucide"):
                    names.add(name)
    return sorted(n for n in names if n not in aliases)


def main() -> int:
    manifest = json.loads(MANIFEST.read_text())
    components: dict = manifest["components"]
    findings: list[tuple[str, str]] = []

    for path, entry in sorted(components.items()):
        if not (ROOT / path).exists():
            findings.append((path, "removed from code; remove or archive it in Figma"))
            continue
        sha = entry.get("syncedAt")
        if not entry.get("figmaNodeId"):
            findings.append((path, "not in Figma yet"))
            continue
        if not sha:
            findings.append((path, "in Figma, code not restyled to match yet"))
        elif not commit_exists(sha):
            findings.append((path, f"sync commit {sha[:10]} not fetched; fetch more history to check"))
        elif changed_since(path, sha):
            findings.append((path, f"changed since Figma sync at {sha[:10]}"))

    for file in sorted((ROOT / UI_DIR).glob("*.tsx")):
        rel = file.relative_to(ROOT).as_posix()
        if rel.endswith(".test.tsx") or rel in components:
            continue
        findings.append((rel, "new component, not in distro/design-system.json"))

    missing_glyphs = lucide_without_glyph()
    if missing_glyphs:
        print(f"{len(missing_glyphs)} lucide icon(s) have no Void glyph yet (they render as lucide):")
        print("  " + ", ".join(missing_glyphs))
        print("  Draw them in distro/scripts/build-glyphs.py and add them to the Figma Glyph set.\n")

    if not findings:
        print("Design system is in sync with Figma.")
        return 0

    print(f"{len(findings)} component(s) need a Figma update ({manifest['figmaFile']}):")
    for path, reason in findings:
        print(f"- {path}: {reason}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
