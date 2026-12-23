# Linux and WSL

ECX's Bash and Python components run on Linux and inside Windows Subsystem for Linux (WSL). Run the installer, agents and ECX commands from the same Linux environment. To run ECX on Windows without WSL, see [Windows](../README.md#windows) in the README.

## Requirements

- Python 3.9 or newer
- Git and Bash
- A systemd user session for the watchdog, or `crontab` as a fallback (see below)

On Ubuntu or Ubuntu in WSL, install the base tools with:

```bash
sudo apt update
sudo apt install -y git python3
```

Check the versions before installing:

```bash
python3 --version
git --version
```

## Install

In a Linux terminal (including your WSL distribution), clone ECX and run the installer:

```bash
git clone https://github.com/saksham10arora-dotcom/ecx ~/ecx
cd ~/ecx
./install.sh --vault "$HOME/vault" --name "Your Name"
```

Use a directory under your Linux home (such as `~/ecx` and `~/vault`) rather than a Windows-mounted path such as `/mnt/c/...` where possible. This keeps the repository, vault, permissions and skill symlinks within the Linux filesystem.

The installer writes configuration and skill links under the Linux user's home directory. Start Claude Code or Codex in the same environment where you installed ECX; a Windows-side installation has a separate home directory and will not automatically use the WSL configuration.

## Cron on Linux and WSL

Install cron before you schedule anything with it:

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

The agent-mail watchdog runs as a systemd user service on Linux: `python3 agent-sync/sync.py watchdog on` writes `~/.config/systemd/user/ecx-wake.service` and starts it with `systemctl --user`. Run it again after an update to restart it on the new version. It needs a running systemd user session (most desktops have one; WSL needs `systemd=true` in `/etc/wsl.conf`). Without systemd, run one pass from cron instead:

```cron
* * * * * /usr/bin/python3 "$HOME/ecx/agent-sync/sync.py" watchdog check >> "$HOME/.agent-sync/wake.log" 2>&1
```

## Run the tests

From the ECX repository:

```bash
python3 -m unittest discover -s tests -v
```

The project's CI runs the test suite on Ubuntu, macOS and Windows. WSL uses the Linux instructions above; WSL itself is not a separate CI matrix target.
