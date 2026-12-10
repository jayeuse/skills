import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("check_versions.py")


class CheckVersionsTest(unittest.TestCase):
    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.repo = Path(directory.name)
        self.git("init", "-q")
        self.write("skills/demo/SKILL.md", "one")
        self.write("skills/demo/VERSION", "0.0.9\n")
        self.commit()
        self.base = self.git("rev-parse", "HEAD")

    def git(self, *args: str) -> str:
        identity = ["-c", "user.name=t", "-c", "user.email=t@example.com"]
        command = ["git", *identity, "-c", "commit.gpgsign=false", *args]
        done = subprocess.run(
            command, cwd=self.repo, check=True, capture_output=True, text=True
        )
        return done.stdout.strip()

    def write(self, path: str, text: str) -> None:
        target = self.repo / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text)

    def commit(self) -> None:
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "change")

    def check(self) -> subprocess.CompletedProcess[str]:
        command = [sys.executable, str(SCRIPT), self.base]
        return subprocess.run(
            command, check=False, cwd=self.repo, capture_output=True, text=True
        )

    def test_changed_skill_needs_a_higher_version(self) -> None:
        self.write("skills/demo/SKILL.md", "two")
        self.commit()
        result = self.check()
        self.assertEqual(result.returncode, 1)
        self.assertIn("demo", result.stdout)

    def test_raised_version_passes(self) -> None:
        self.write("skills/demo/SKILL.md", "two")
        self.write("skills/demo/VERSION", "0.0.10\n")
        self.commit()
        self.assertEqual(self.check().returncode, 0)

    def test_every_skill_needs_a_valid_version(self) -> None:
        self.write("skills/new/SKILL.md", "one")
        self.commit()
        missing = self.check()
        self.write("skills/new/VERSION", "1\n")
        self.commit()
        invalid = self.check()
        self.assertEqual((missing.returncode, invalid.returncode), (1, 1))
        self.assertIn("new", missing.stdout)

    def test_lower_version_fails(self) -> None:
        self.write("skills/demo/VERSION", "0.0.8\n")
        self.commit()
        self.assertEqual(self.check().returncode, 1)

    def test_deleted_skill_passes(self) -> None:
        self.git("rm", "-q", "-r", "skills/demo")
        self.commit()
        self.assertEqual(self.check().returncode, 0)


if __name__ == "__main__":
    unittest.main()
