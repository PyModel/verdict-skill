"""check_configs.py passes on this repository and catches the breakages it exists for."""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "check_configs.py"
SHIPPED = [".claude-plugin", ".codex-plugin", "plugin.json", "skills"]


class CheckConfigs(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp()) / "repo"
        self.addCleanup(shutil.rmtree, self.tmp.parent)
        self.tmp.mkdir()
        for name in SHIPPED:
            src = ROOT / name
            (shutil.copytree if src.is_dir() else shutil.copy)(src, self.tmp / name)

    def check(self, root=None):
        return subprocess.run([sys.executable, str(SCRIPT), str(root or self.tmp)],
                              capture_output=True, text=True, check=False)

    def test_this_repository_passes(self):
        proc = self.check(ROOT)
        self.assertEqual(0, proc.returncode, proc.stdout)

    def test_manifests_that_disagree_on_version_fail(self):
        path = self.tmp / "plugin.json"
        manifest = json.loads(path.read_text())
        manifest["version"] = "0.0.1"
        path.write_text(json.dumps(manifest))
        self.assertIn("disagree on version", self.check().stdout)

    def test_a_broken_reference_link_fails(self):
        (self.tmp / "skills" / "verdict" / "reference" / "tools.md").unlink()
        proc = self.check()
        self.assertEqual(1, proc.returncode)
        self.assertIn("links reference/tools.md", proc.stdout)

    def test_a_key_shaped_string_fails(self):
        token = "gh" + "p_" + "a" * 36
        (self.tmp / "notes.md").write_text(f"token {token}\n")
        self.assertIn("notes.md: contains something shaped like a key", self.check().stdout)

    def test_an_unknown_frontmatter_key_fails(self):
        skill = self.tmp / "skills" / "verdict" / "SKILL.md"
        skill.write_text(skill.read_text().replace("---\nname:", "---\nlicense: MIT\nname:", 1))
        self.assertIn("frontmatter keys must be", self.check().stdout)


if __name__ == "__main__":
    unittest.main()
