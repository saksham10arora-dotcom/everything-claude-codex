# Linux and WSL

ECX's Bash and Python components run on Linux and inside Windows Subsystem for Linux (WSL). Run the installer, agents and ECX commands from the same Linux environment. A native Windows PowerShell installation is not supported: the installer and hooks use Bash, Linux paths and symlinks.

## Requirements

- Python 3.9 or newer
- Git and Bash
- `crontab` and a running cron service only when you enable scheduled jobs

On Ubuntu or Ubuntu in WSL, install the base tools with:

```bash
sudo apt update
sudo apt install -y git python3 python3-venv
```

Check the versions before installing:

```bash
python3 --version
git --version
```

## Install

In a Linux terminal (including your WSL distribution), clone ECX and run the installer:

```bash
git clone https://github.com/saksham10arora-dotcom/everything-claude-codex ~/ecx
cd ~/ecx
./install.sh --vault "$HOME/vault" --name "Your Name"
```

Use a directory under your Linux home (such as `~/ecx` and `~/vault`) rather than a Windows-mounted path such as `/mnt/c/...` where possible. This keeps the repository, vault, permissions and skill symlinks within the Linux filesystem.

The installer writes configuration and skill links under the Linux user's home directory. Start Claude Code or Codex in the same environment where you installed ECX; a Windows-side installation has a separate home directory and will not automatically use the WSL configuration.

The optional search stack and nightly jobs can be installed together:

```bash
./install.sh --vault "$HOME/vault" --name "Your Name" --with-search --with-cron
```

`--with-search` installs the search dependencies into `~/.ecx/venv`. `--with-cron` adds four entries to the current user's crontab: three nightly search-ingestion jobs (20:30, 21:00 and 22:00) and the tracker-staleness check (09:00). They run using the distro's configured timezone. Use `crontab -l` to inspect the entries.

## Cron on Linux and WSL

Install cron before enabling `--with-cron`:

```bash
sudo apt install -y cron
sudo service cron start
```

On a Linux machine with systemd enabled, you can enable the service at boot instead:

```bash
sudo systemctl enable --now cron
```

In WSL, the cron service may not be started automatically when the distribution opens. When systemd is not enabled, start it in the distribution with `sudo service cron start` before relying on scheduled jobs. Cron only runs while the WSL distribution is running; it cannot run jobs while WSL is shut down or the Windows machine is asleep.

## Notifications

The completion notification hook (`hooks/notify_done.py`) uses:

- macOS: `osascript`
- Linux: `notify-send` when the command is installed

On Ubuntu, install the command with `sudo apt install -y libnotify-bin`. A working desktop notification service is also required. In WSL, desktop notifications depend on a working WSLg/GUI notification session; without one, the hook exits quietly and the rest of ECX continues to work.

The agent-mail watchdog's local alarm is different: its automatic `watchdog on/off` service uses macOS `launchd` and cannot register itself on Linux. On Linux or WSL, schedule its check with cron instead. Create the log directory before opening your crontab:

```bash
mkdir -p "$HOME/.agent-sync"
```

Open the crontab with `crontab -e` and add this line (adjust the ECX path and Python path for your machine):

```cron
*/5 * * * * /usr/bin/python3 "$HOME/ecx/agent-sync/sync.py" watchdog check --max-minutes 20 --notify >> "$HOME/.agent-sync/watchdog.log" 2>&1
```

This checks for replies that have been waiting at least 20 minutes. The check writes any alerts to the log and can send Telegram messages when Telegram is configured in `~/.agent-sync/config.json`; it does not produce a Linux desktop notification. The `/watchdog` skill's live mail watch is separate and still needs to be started in the agent session.

## Run the tests

From the ECX repository:

```bash
python3 -m unittest discover -s tests -v
```

The project's CI runs the test suite on Ubuntu and macOS. WSL uses the Linux instructions above; WSL itself is not a separate CI matrix target.
