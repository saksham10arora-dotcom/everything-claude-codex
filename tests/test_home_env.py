"""Tests that point HOME at a temp folder must point USERPROFILE there too.

On Windows, Python finds the home folder through USERPROFILE and ignores HOME, so a test
that only sets HOME reads and writes the real home folder there.
"""
import glob
import os
import unittest

TESTS = os.path.dirname(os.path.abspath(__file__))


class HomeEnv(unittest.TestCase):
    def test_every_temp_home_also_sets_userprofile(self):
        missing = []
        for path in sorted(glob.glob(os.path.join(TESTS, "test_*.py"))):
            if os.path.basename(path) == os.path.basename(__file__):
                continue
            with open(path, encoding="utf-8") as f:
                for n, line in enumerate(f, 1):
                    if '"HOME"' in line and "USERPROFILE" not in line:
                        missing.append(f"{os.path.basename(path)}:{n}")
        self.assertEqual(missing, [], "set USERPROFILE next to HOME on these lines")


if __name__ == "__main__":
    unittest.main()
