#!/usr/bin/env python3
"""Check every shipped manifest and the skill itself. Exit 1 on any failure.

- Every JSON manifest parses, and the three plugin manifests agree on name and version.
- SKILL.md has frontmatter that starts with `name` and `description`, the name matches
  its folder, and the description stays within the 1024-character limit agents enforce.
- Every relative file the skill links (`reference/tools.md`, ...) exists.
- No file in the repo contains something shaped like an API key or token.

Usage: check_configs.py [ROOT]   (default: this repository)
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parents[1]
SKILL_DIR = ROOT / "skills" / "verdict"
# Frontmatter keys the skill may carry beyond name and description.
EXTRA_KEYS = {"mcpServers"}
MANIFESTS = [
    ROOT / ".claude-plugin" / "plugin.json",
    ROOT / ".claude-plugin" / "marketplace.json",
    ROOT / ".codex-plugin" / "plugin.json",
    ROOT / "plugin.json",
]
SECRET_SHAPES = [
    re.compile(r"apikey_[0-9a-f]{20,}"),
    re.compile(r"\bsk-[A-Za-z0-9_-]{20,}"),
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
]
LINK_REF = re.compile(r"\]\(((?![a-z]+:)[\w./-]+\.md)(?:#[\w-]+)?\)")
TEXT_SUFFIXES = {".md", ".json", ".py", ".yaml", ".yml", ".txt", ".toml", ".sh"}

errors: list[str] = []

parsed = {}
for path in MANIFESTS:
    try:
        parsed[path] = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"{path.relative_to(ROOT)}: {exc}")

plugins = [parsed.get(p) for p in (MANIFESTS[0], MANIFESTS[2], MANIFESTS[3])]
if all(plugins):
    if len({p.get("name") for p in plugins}) != 1:
        errors.append("plugin manifests disagree on name")
    if len({p.get("version") for p in plugins}) != 1:
        errors.append("plugin manifests disagree on version")
    if plugins[0].get("name") != SKILL_DIR.name:
        errors.append(f"plugin name {plugins[0].get('name')!r} does not match skills/{SKILL_DIR.name}")
market = parsed.get(MANIFESTS[1])
if market and plugins[0] and [p.get("name") for p in market.get("plugins", [])] != [plugins[0].get("name")]:
    errors.append("marketplace.json must list exactly the one plugin")

skill_md = SKILL_DIR / "SKILL.md"
try:
    skill = skill_md.read_text(encoding="utf-8")
except OSError as exc:
    errors.append(f"{skill_md.relative_to(ROOT)}: {exc}")
    skill = ""
match = re.match(r"^---\n(.*?)\n---\n", skill, re.S)
if skill and not match:
    errors.append("skills/verdict/SKILL.md: no frontmatter")
if match:
    front = match.group(1)
    keys = [line.split(":", 1)[0] for line in front.splitlines() if re.match(r"^\w", line)]
    if keys[:2] != ["name", "description"] or not set(keys[2:]) <= EXTRA_KEYS:
        errors.append(f"skills/verdict/SKILL.md: frontmatter keys must be name, description, then any of "
                      f"{sorted(EXTRA_KEYS)}; found {keys}")
    name = re.search(r"^name:\s*(.+)$", front, re.M)
    if not name or name.group(1).strip() != SKILL_DIR.name:
        errors.append("skills/verdict/SKILL.md: name does not match its folder")
    description = re.search(r"^description:\s*(.+)$", front, re.M)
    if not description:
        errors.append("skills/verdict/SKILL.md: no one-line description")
    elif len(description.group(1).strip()) > 1024:
        errors.append("skills/verdict/SKILL.md: description is over 1024 characters")

for md in SKILL_DIR.rglob("*.md"):
    for ref in LINK_REF.findall(md.read_text(encoding="utf-8")):
        if not (md.parent / ref).exists():
            errors.append(f"{md.relative_to(ROOT)}: links {ref}, which does not exist")

for path in ROOT.rglob("*"):
    if path.is_file() and ".git" not in path.parts and path.suffix in TEXT_SUFFIXES:
        text = path.read_text(encoding="utf-8", errors="ignore")
        if any(shape.search(text) for shape in SECRET_SHAPES):
            errors.append(f"{path.relative_to(ROOT)}: contains something shaped like a key or token")

for e in errors:
    print(f"error: {e}")
print("ok" if not errors else f"{len(errors)} error(s)")
sys.exit(1 if errors else 0)
