#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Check a plugin marketplace: manifests, skill frontmatter, links, laptop paths, and the guide's table if it has one.

    uv run --script scripts/check.py [repo root]
"""
import json
import re
import sys
from pathlib import Path

LAPTOP = re.compile(r"/Users/\w|/home/\w|[A-Z]:\\Users\\|~/(Documents|Desktop|Downloads)")
LINK = re.compile(r"\]\((?!https?:|mailto:|#)([^)\s#]+)")


def frontmatter(text: str) -> dict[str, str]:
    match = re.match(r"---\n(.*?)\n---\n", text, re.S)
    pairs = (line.partition(":") for line in (match[1] if match else "").splitlines() if not line.startswith(" "))
    return {key.strip(): value.strip().strip("\"'") for key, _, value in pairs}


def guide_table(root: Path) -> dict[str, set[str]] | None:
    page = root / "plugins/guide/skills/guide/SKILL.md"
    if not page.is_file():
        return None
    rows = {}
    for line in page.read_text().splitlines():
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) == 4 and re.fullmatch(r"`[a-z0-9-]+`", cells[0]):
            rows[cells[0].strip("`")] = set(re.findall(r"`([a-z0-9-]+)`", cells[2]))
    return rows


def check(root: Path) -> list[str]:
    problems: list[str] = []
    listed: dict[str, set[str]] = {}
    for entry in json.loads((root / ".claude-plugin/marketplace.json").read_text())["plugins"]:
        name, plugin = entry["name"], root / entry["source"]
        manifest = plugin / ".claude-plugin/plugin.json"
        if not manifest.is_file():
            problems.append(f"{name}: no {manifest.relative_to(root)}")
            continue
        meta = json.loads(manifest.read_text())
        if meta.get("name") != name:
            problems.append(f"{name}: plugin.json is named {meta.get('name')!r}")
        if not meta.get("version"):
            problems.append(f"{name}: no version, so installed copies never update")
        skills = sorted(plugin.glob("skills/*/SKILL.md"))
        listed[name] = {skill.parent.name for skill in skills}
        for skill in skills:
            where, text = skill.relative_to(root), skill.read_text()
            head = frontmatter(text)
            if head.get("name") != skill.parent.name:
                problems.append(f"{where}: its name is not its folder's name")
            if not 0 < len(head.get("description", "")) <= 1024:
                problems.append(f"{where}: the description must have 1 to 1,024 characters")
            for target in LINK.findall(text):
                if not (skill.parent / target).exists():
                    problems.append(f"{where}: broken link {target}")
        for page in plugin.rglob("*.md"):
            for number, line in enumerate(page.read_text().splitlines(), 1):
                if LAPTOP.search(line):
                    problems.append(f"{page.relative_to(root)}:{number}: a path on one person's machine")
    for folder in sorted((root / "plugins").iterdir()):
        if folder.is_dir() and folder.name not in listed:
            problems.append(f"plugins/{folder.name}: not in marketplace.json, so nobody can install it")
    table = guide_table(root)
    if table is not None and table != listed:
        problems.append("the guide's table and the plugins disagree")
    return problems


if __name__ == "__main__":
    found = check(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1])
    print("\n".join(found) or "marketplace: no problems")
    sys.exit(bool(found))
