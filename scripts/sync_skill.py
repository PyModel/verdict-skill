#!/usr/bin/env python3
"""Keep skills/verdict identical to the skill shipped in @pymodel/verdict-mcp.

The skill's source of truth is the verdict-mcp package. This repository ships the
same files as a plugin, pinned to the package version in .claude-plugin/plugin.json.

  sync_skill.py            replace skills/verdict with the pinned package's copy
  sync_skill.py --check    exit 1 and list every difference; change nothing

To move to a new release, set the same version in the three plugin manifests,
then run sync_skill.py.

--from takes a package tarball (.tgz) or an unpacked package folder instead of
downloading the pinned version with npm. --root points at another checkout.
"""

import argparse
import json
import shutil
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

PACKAGE = "@pymodel/verdict-mcp"
SKILL = "verdict"


def pinned_version(root: Path) -> str:
    return json.loads((root / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))["version"]


def unpack(source: Path, work: Path) -> Path:
    """Return the package folder (the one holding skills/) from a tarball or a folder."""
    if source.is_dir():
        return source
    with tarfile.open(source) as tar:
        tar.extractall(work, filter="data")
    return work / "package"


def download(version: str, work: Path) -> Path:
    proc = subprocess.run(["npm", "pack", f"{PACKAGE}@{version}", "--pack-destination", str(work)],
                          capture_output=True, text=True, check=False)
    tarballs = list(work.glob("*.tgz"))  # npm's --json shape differs between majors; the file does not
    if proc.returncode != 0 or len(tarballs) != 1:
        sys.exit(f"error: npm pack {PACKAGE}@{version} failed:\n{proc.stderr.strip()}")
    return tarballs[0]


def files(folder: Path) -> dict[str, bytes]:
    return {p.relative_to(folder).as_posix(): p.read_bytes()
            for p in sorted(folder.rglob("*")) if p.is_file() and "__pycache__" not in p.parts}


def differences(want: dict[str, bytes], have: dict[str, bytes]) -> list[str]:
    out = [f"missing: {name}" for name in sorted(want.keys() - have.keys())]
    out += [f"extra: {name}" for name in sorted(have.keys() - want.keys())]
    out += [f"differs: {name}" for name in sorted(want.keys() & have.keys()) if want[name] != have[name]]
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help="report differences and change nothing")
    parser.add_argument("--from", dest="source", type=Path, help="package tarball or folder to use instead of npm")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1], help=argparse.SUPPRESS)
    args = parser.parse_args(argv)

    root = args.root.resolve()
    version = pinned_version(root)
    target = root / "skills" / SKILL
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        package = unpack(args.source or download(version, work), work)
        manifest = json.loads((package / "package.json").read_text(encoding="utf-8"))
        if manifest.get("name") != PACKAGE or manifest.get("version") != version:
            print(f"error: source is {manifest.get('name')}@{manifest.get('version')}, "
                  f"but the plugin pins {PACKAGE}@{version}")
            return 1
        source = package / "skills" / SKILL
        if not (source / "SKILL.md").is_file():
            print(f"error: {PACKAGE}@{version} ships no skills/{SKILL}/SKILL.md")
            return 1
        diff = differences(files(source), files(target) if target.is_dir() else {})
        if not diff:
            print(f"skills/{SKILL} matches {PACKAGE}@{version}")
            return 0
        if args.check:
            print(f"skills/{SKILL} differs from {PACKAGE}@{version}:")
            print("\n".join(f"  {line}" for line in diff))
            print("Fix the skill in verdict-mcp, release it, then run scripts/sync_skill.py.")
            return 1
        if target.exists():
            shutil.rmtree(target)
        shutil.copytree(source, target)
        print(f"synced skills/{SKILL} from {PACKAGE}@{version} ({len(diff)} change(s))")
        return 0


if __name__ == "__main__":
    sys.exit(main())
