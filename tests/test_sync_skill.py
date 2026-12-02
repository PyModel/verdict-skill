"""sync_skill.py keeps skills/verdict byte-identical to the pinned verdict-mcp package."""

import json
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "sync_skill.py"


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


class SyncSkill(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.root = self.tmp / "repo"
        write(self.root / ".claude-plugin" / "plugin.json", json.dumps({"name": "verdict", "version": "9.9.9"}))
        self.package = self.tmp / "package"
        write(self.package / "package.json", json.dumps({"name": "@pymodel/verdict-mcp", "version": "9.9.9"}))
        write(self.package / "skills" / "verdict" / "SKILL.md", "---\nname: verdict\n---\nbody\n")
        write(self.package / "skills" / "verdict" / "reference" / "tools.md", "tools\n")

    def run_sync(self, *args, source=None):
        return subprocess.run([sys.executable, str(SCRIPT), "--root", str(self.root),
                               "--from", str(source or self.package), *args],
                              capture_output=True, text=True, check=False)

    def tree(self):
        skill = self.root / "skills" / "verdict"
        return {p.relative_to(skill).as_posix(): p.read_text() for p in skill.rglob("*") if p.is_file()}

    def test_check_fails_and_writes_nothing_when_the_skill_is_missing(self):
        proc = self.run_sync("--check")
        self.assertEqual(1, proc.returncode, proc.stdout)
        self.assertIn("missing: SKILL.md", proc.stdout)
        self.assertFalse((self.root / "skills").exists())

    def test_sync_copies_the_package_skill_then_check_passes(self):
        self.assertEqual(0, self.run_sync().returncode)
        self.assertEqual({"SKILL.md": "---\nname: verdict\n---\nbody\n", "reference/tools.md": "tools\n"}, self.tree())
        proc = self.run_sync("--check")
        self.assertEqual(0, proc.returncode, proc.stdout)
        self.assertIn("matches @pymodel/verdict-mcp@9.9.9", proc.stdout)

    def test_check_reports_edited_and_extra_files(self):
        self.run_sync()
        write(self.root / "skills" / "verdict" / "SKILL.md", "edited\n")
        write(self.root / "skills" / "verdict" / "notes.md", "local\n")
        proc = self.run_sync("--check")
        self.assertEqual(1, proc.returncode)
        self.assertIn("differs: SKILL.md", proc.stdout)
        self.assertIn("extra: notes.md", proc.stdout)

    def test_sync_removes_files_the_package_dropped(self):
        self.run_sync()
        (self.package / "skills" / "verdict" / "reference" / "tools.md").unlink()
        self.assertEqual(0, self.run_sync().returncode)
        self.assertEqual({"SKILL.md": "---\nname: verdict\n---\nbody\n"}, self.tree())

    def test_refuses_a_package_version_other_than_the_pin(self):
        write(self.package / "package.json", json.dumps({"name": "@pymodel/verdict-mcp", "version": "1.0.0"}))
        proc = self.run_sync()
        self.assertEqual(1, proc.returncode)
        self.assertIn("plugin pins @pymodel/verdict-mcp@9.9.9", proc.stdout)
        self.assertFalse((self.root / "skills").exists())

    def test_reads_a_package_tarball(self):
        tgz = self.tmp / "pkg.tgz"
        with tarfile.open(tgz, "w:gz") as tar:
            tar.add(self.package, arcname="package")
        self.assertEqual(0, self.run_sync(source=tgz).returncode)
        self.assertIn("SKILL.md", self.tree())


if __name__ == "__main__":
    unittest.main()
