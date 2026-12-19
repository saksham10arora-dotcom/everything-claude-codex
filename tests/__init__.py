"""Keep hook side effects out of the real home folder while tests run."""
import os
import tempfile

os.environ.setdefault("ECX_GUARD_LOG", os.path.join(tempfile.mkdtemp(), "guard.jsonl"))
os.environ.setdefault("ECX_CLAUDE_BIN", "")   # "" = no claude command: no test registers a plugin with a real Claude
