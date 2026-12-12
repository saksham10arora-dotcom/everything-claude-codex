"""Run transcript readers and mail tests against fixtures in a temporary home."""
import os


def sync_env(home):
    # These overrides take precedence over HOME when running inside an agent.
    env = {k: v for k, v in os.environ.items()
           if k not in ("CODEX_HOME", "CLAUDE_CONFIG_DIR") and not k.startswith("AGENT_SYNC_")}
    env.update(HOME=home, USERPROFILE=home, AGENT_SYNC_DIR=os.path.join(home, ".agent-sync"))
    return env
