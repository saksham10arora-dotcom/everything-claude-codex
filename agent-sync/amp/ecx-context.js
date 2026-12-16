// ECX context bridge for Amp.
import { execFileSync } from 'node:child_process';

const [python, ...bridgeArgs] = __ECX_ARGUMENTS__;
const vault = __ECX_VAULT__;

export default function (amp) {
  amp.on('agent.start', () => {
    try {
      const content = execFileSync(python, bridgeArgs, {
        encoding: 'utf8',
        env: { ...process.env, ECX_VAULT: vault },
        timeout: 8000,
        stdio: ['ignore', 'pipe', 'ignore'],
      }).trim();
      if (content) return { message: { content } };
    } catch {
      // Skip context if Python or the shared session store is unavailable.
    }
  });
}
