"""Run two independent unittest discoveries on one macOS pull request runner."""
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import tempfile

DISCOVER = [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"]
PATTERNS = ("test_ecx*.py", "test_[!e]*.py")


def can_split():
    # A future test_email.py, nested package or custom loader needs ordinary discovery.
    root = Path("tests")
    left, right = (set(root.glob(pattern)) for pattern in PATTERNS)
    return (left and right and left.isdisjoint(right)
            and left | right == set(root.glob("test*.py"))
            and not any(root.glob("*/__init__.py"))
            and all(p.is_file() and b"load_tests" not in p.read_bytes() for p in root.glob("*.py")))


def main():
    if not can_split():
        return subprocess.call(DISCOVER)

    # Stream the first report and spool the second so tracebacks never interleave.
    with tempfile.TemporaryDirectory() as root, tempfile.TemporaryFile() as log:
        workers = []
        try:
            for pattern in PATTERNS:
                home = tempfile.mkdtemp(dir=root)
                env = dict(os.environ, HOME=home, USERPROFILE=home, TMPDIR=home,
                           ECX_GUARD_LOG=os.path.join(home, "guard.jsonl"))
                workers.append(subprocess.Popen(DISCOVER + ["-p", pattern], env=env,
                                                stdout=log if workers else None, stderr=subprocess.STDOUT))
            first, second = [worker.wait() for worker in workers]
            log.seek(0)
            shutil.copyfileobj(log, sys.stdout.buffer)
            return first or second
        finally:
            for worker in workers:
                if worker.poll() is None:
                    worker.kill()
                    worker.wait()


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, signal.default_int_handler)
    sys.exit(main())
