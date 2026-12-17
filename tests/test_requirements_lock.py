"""Guard the dependency lockfile: every install must be pinned and hashed."""

from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parent.parent
_NAME = r"[A-Za-z0-9][A-Za-z0-9._-]*"


def _canonical(name):
    return re.sub(r"[-_.]+", "-", name).lower()


def _logical_lines(path):
    text = path.read_text(encoding="utf-8").replace("\\\n", " ")
    for line in text.splitlines():
        line = re.sub(r"(^|\s)#.*$", "", line).strip()
        if line:
            yield line


class RequirementsLockTests(unittest.TestCase):
    def setUp(self):
        self.locked = list(_logical_lines(ROOT / "requirements.txt"))

    def test_every_locked_requirement_is_pinned_and_hashed(self):
        self.assertTrue(self.locked)
        for line in self.locked:
            with self.subTest(requirement=line.split(" ", 1)[0]):
                # Also rejects option lines, URLs and extra indexes.
                self.assertRegex(line, rf"^{_NAME}==[^\s;*]+(\s|$)")
                self.assertRegex(line, r"\s--hash=sha256:[0-9a-f]{64}(\s|$)")

    def test_every_direct_requirement_is_locked(self):
        locked = {_canonical(re.match(_NAME, line).group()) for line in self.locked}
        direct = {
            _canonical(re.match(_NAME, line).group())
            for line in _logical_lines(ROOT / "requirements.in")
        }
        self.assertTrue(direct)
        self.assertEqual(direct - locked, set())


if __name__ == "__main__":
    unittest.main()
