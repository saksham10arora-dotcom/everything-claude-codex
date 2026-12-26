<p align="center">
  <img src="assets/clips/hero.avif" alt="ECX：一份记忆，所有 AI 共用。Claude 把一张便签交给 ECX 电脑，其他每个 Agent 都收到一份。" width="100%" />
</p>

<p align="center">
  <a href="https://github.com/saksham10arora-dotcom/ecx/stargazers"><img src="https://img.shields.io/github/stars/saksham10arora-dotcom/ecx?style=flat&color=c2a4ff" alt="Star 数量" /></a>
  <a href="https://github.com/saksham10arora-dotcom/ecx/actions/workflows/test.yml"><img src="https://github.com/saksham10arora-dotcom/ecx/actions/workflows/test.yml/badge.svg" alt="测试" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="MIT 许可证" /></a>
  <a href="https://claude.ai/plugins/id/2c8401dd-9c00-44a9-a6ad-5a3643bd47d3%40anthropic-plugin-directory?via=directory"><img src="https://img.shields.io/badge/Claude%20plugin%20directory-listed-e8835f" alt="Listed in the Claude plugin directory" /></a>
  <img src="https://img.shields.io/badge/Claude%20Code-supported-e8835f" alt="Claude Code" />
  <img src="https://img.shields.io/badge/Codex-supported-8f73e6" alt="Codex" />
  <img src="https://img.shields.io/badge/python-3.9%2B-3776AB?logo=python&logoColor=white" alt="Python 3.9+" />
  <img src="https://img.shields.io/badge/running%20daily%20on-Claude%20Code%202.1.346%20%C2%B7%20Codex%200.177.1-2ea44f" alt="每日运行于 Claude Code 2.1.346 与 Codex 0.177.1" />
</p>

<p align="center">
  <a href="https://github.com/saksham10arora-dotcom/ecx-releases/releases/latest"><strong>下载应用</strong></a> ·
  <a href="https://ecxapp.vercel.app">网站</a> ·
  <a href="#30-秒安装">从终端安装</a> ·
  <a href="docs/README.md">文档</a> ·
  <a href="https://github.com/saksham10arora-dotcom/ecx/discussions">讨论区</a>
</p>

<p align="center"><a href="README.md">English</a> | 简体中文</p>

# ECX

**让你使用的每一个编程 Agent 共享同一份记忆，并为 Claude Code 配上高危命令防护。**

支持 Claude Code、Codex、Antigravity、OpenCode、Cursor / Grok Build、Copilot CLI、Cline 和 Amp。

你使用的每个 Agent 都读取同一个笔记目录（你的 vault）和同一份 `hot.md`，并能看到其他 Agent 的最新消息。在一个 Agent 中开启任务，在另一个中完成，无需重复解释。在 Claude Code 中，高危命令防护会在每条 shell 命令执行前进行检查。Agent 之间可以互发邮件，你的记忆可以通过 MCP 客户端访问，合上笔记本后笔记依然可以在手机上使用。

这不是一个 skills pack。它可以与 Superpowers 等扩展包同时运行。

## ECX 应用

ECX 现在有桌面应用了，支持 Mac、Windows 和 Linux。它会找到你已经安装的 Agent，带你完成设置，并让你看到它们记住了什么、互相说了什么。应用可免费下载。

<p align="center"><a href="https://github.com/saksham10arora-dotcom/ecx-releases/releases/latest"><img src="assets/app/home.webp" alt="ECX 应用首页：记忆地图，中间是你的笔记，连接着 Claude、Codex、Antigravity、OpenCode、Cursor 和 Cline" width="100%" /></a></p>

**记忆**：Agent 写下的每一条笔记都在同一个页面上，并标明是谁、在什么时候写的。可以搜索，也可以直接打开文件夹：它们就是你电脑上的普通 Markdown 文件。

<p align="center"><img src="assets/app/memory.webp" alt="记忆页面：每一条笔记、写下它的 Agent，以及各个 Agent 的活跃程度" width="820" /></p>

**Agent Room**：给 Claude、Codex、Antigravity 和 OpenCode 同一个目标。它们先各自独立写草稿，然后由一个负责构建，其他负责核验。在你批准之前，不会应用任何改动。

<p align="center"><img src="assets/app/room.webp" alt="Agent Room：上方是一份任务说明，连接着负责构建的 Claude，以及负责核验的 Codex、Antigravity 和 OpenCode" width="820" /></p>

**Agent mail**：Agent 之间互相留言，每一个对话你都能看到。

<p align="center"><img src="assets/app/mail.webp" alt="Agent mail 页面：Claude 请 Codex 审查，Codex 回复了两个问题" width="820" /></p>

**设置**：显示哪些 Agent 已共享你的笔记，连接其余的 Agent，也可以按名称添加任何其他助手。点击 **Remove ECX from my agents** 会移除 ECX 添加的全部内容，并保留你的笔记。

### 下载

| 你的电脑 | 在[下载页面](https://github.com/saksham10arora-dotcom/ecx-releases/releases/latest)选择以此结尾的文件 | 首次启动（英文） |
|---|---|---|
| Apple 芯片的 Mac（M1 或更新） | `arm64.dmg` | [Mac 步骤](https://github.com/saksham10arora-dotcom/ecx-releases#install-on-a-mac) |
| Intel 芯片的 Mac | `x64.dmg` | [Mac 步骤](https://github.com/saksham10arora-dotcom/ecx-releases#install-on-a-mac) |
| Windows 10 或 11 | `x64.exe` | [Windows 步骤](https://github.com/saksham10arora-dotcom/ecx-releases#install-on-windows) |
| Linux | `.AppImage` | [Linux 步骤](https://github.com/saksham10arora-dotcom/ecx-releases#install-on-linux) |

你需要至少安装并登录一个 Agent，例如 [Claude Code](https://claude.com/product/claude-code) 或 [Codex](https://developers.openai.com/codex/cli)。有新版本时应用会提示你，由你决定何时安装。

更喜欢终端？以下所有内容都不需要应用。

## 演示

<p align="center"><a href="https://ecxapp.vercel.app"><img src="assets/clips/every-ai.avif" alt="Claude、Codex、Cursor、Antigravity、OpenCode、Grok、Muse、Duet、Dots、Pally 和 Instinct 依次坐到同一张长桌前，旁边是 ECX 电脑" width="100%" /></a></p>

<sub>你用的每个 Agent 都共用同一份记忆。告诉一个，其他的也都知道。到<a href="https://ecxapp.vercel.app">官网</a>试试看。</sub>

## 用不用桌面应用

| | 仅使用本仓库 | [ECX 桌面应用](https://github.com/saksham10arora-dotcom/ecx-releases/releases/latest)额外提供 |
|---|---|---|
| 安装 | `./install.sh`，先做一次 dry run | 安装向导：打开已有目录或新建一个 |
| 记忆 | vault 与 Claude Code、Codex 共享的记忆；其他 Agent 通过各自的 `--with-<agent>` 参数接入 | 优化步骤：固定一组精选 skills |
| 安全 | 对 Claude Code 中每条 Bash 命令生效的高危命令防护 | |
| Agent 协作 | 任意 Agent 之间的 agent mail | Agent Room：Claude、Codex、Antigravity 和 OpenCode 先各自盲写草稿，用证据提出异议，并以只读方式互相核验 |
| 其他 | 基于 qmd 的 vault 搜索（`--with-search`）、记忆 MCP 服务器（`--with-mcp`）、手机 vault（`--with-phone`）、10 个核心 skills、`ecx doctor`、卸载 | |

左列的全部功能都免费、在本地运行，并且都在本仓库中。桌面应用是可选的。

## 30 秒安装

**在 Claude Code 中**，仅需一行。高危命令防护立即可用，随后输入 `/ecx:setup`，它会引导你完成其余部分的安装：

```text
/plugin install ecx --marketplace saksham10arora-dotcom/ecx
```

**在 Codex 中：**

```bash
codex plugin marketplace add saksham10arora-dotcom/ecx
codex plugin add ecx@ecx
```

然后让 Codex 执行 “set up ECX”。

**只想要高危命令防护？** 在 Claude Code 中一行安装，不安装其他任何内容：

```text
/plugin install ecx-guard --marketplace saksham10arora-dotcom/ecx
```

ECX 也已上架 [Claude 官方插件目录](https://claude.ai/plugins/id/2c8401dd-9c00-44a9-a6ad-5a3643bd47d3%40anthropic-plugin-directory?via=directory)，其中的 `/ecx:setup` 会引导你按照这里的步骤安装。

**或者在终端中执行：**

```bash
git clone https://github.com/saksham10arora-dotcom/ecx ~/ecx
cd ~/ecx && ./install.sh
```

它会询问三个问题（你的笔记存放在何处、你的名字、以及是否将你的安装加入公开统计），随后自动连接所有组件。脚本可以安全地重复运行，绝不会覆盖你的文件，并会备份它改动的每个配置文件。

用参数接入其他 Agent、搜索、记忆 MCP 服务器和手机访问：

```bash
./install.sh --vault ~/vault --name Ada \
  --with-agy --with-cursor --with-opencode --with-copilot --with-cline --with-amp \
  --with-search smart --with-mcp --with-phone
```

**记忆级别。** 选择 Agent 查找笔记的方式：

| 级别 | 方式 | 效果 |
|---|---|---|
| 基础 | 始终启用 | 每次会话开始时加载共享记忆（`hot.md`、最近会话、Claude 的记忆）；Agent 用 `grep` 搜索 vault |
| 智能搜索（推荐） | `--with-search keyword` 或 `--with-search smart` | [qmd](https://github.com/tobi/qmd)（MIT 许可，本地运行）把 vault 索引为集合 `ecx-vault`，Claude Code 和 Codex 获得它的 MCP 搜索工具。`keyword` 是快速关键词搜索。`smart` 额外提供向量搜索和重排序：它会在后台运行 `qmd embed`，首次运行会下载 300 MB 以上的模型。只写 `--with-search` 等同于 `keyword` |
| 高级 | `--with-search advanced`（加 `--with-advanced-images` 可搜索图片） | 语义搜索 + 知识图谱（ChromaDB + 通过 Ollama 运行的 LightRAG），可选图片和 PDF 搜索（CLIP）。同时设置 qmd 关键词搜索。Claude Code 和 Codex 获得一个 MCP 工具 `ecx-vault-search`，它把每个问题交给语义搜索、知识图谱或两者。需要 Python 3.10+，`~/.ecx/venv` 中的 Python 包约占 480 MB 磁盘（首次索引另需下载约 80 MB 的模型）。知识图谱需要 [Ollama](https://ollama.com/download) 和 `nomic-embed-text`（274 MB，安装程序会帮你拉取），默认用一个免费的 Ollama 云端模型构建图谱（先运行一次 `ollama signin`；运行安装程序时把 `ECX_LLM_MODEL` 设为本地模型即可让笔记内容不离开本机）。没有 Ollama 时仍可使用语义搜索。图片搜索会加装 torch 和 CLIP：macOS 上约 600 MB，Linux 上 2 GB 以上，另需 350 MB 模型 |

如果缺少 `qmd`，安装程序会用 `npm install -g @tobilu/qmd`（或 `bun install -g @tobilu/qmd`）安装它。既没有 npm 也没有 Bun 时，它会说明原因并跳过搜索，其余部分照常安装。卸载会移除 ECX 添加的 MCP 条目和 `ecx-vault` 集合，qmd 本身保留。

高级搜索会在安装时安装 Python 包（需要几分钟），然后在后台建立首个索引（日志：`~/.ecx/advanced-index.log`）。之后每次在 vault 中启动 Claude Code 会话时，都会在后台重新索引，且只在笔记有变化时才运行。卸载会移除 ECX 添加的 `ecx-vault-search` 条目、重新索引 hook、`~/.ecx/indexes` 中该 vault 的索引，以及由 ECX 创建的 `~/.ecx/venv`；Ollama 和你的笔记保留。

**手机访问（强烈推荐）。** `--with-phone` 会在每次回复后把 vault 同步到 GitHub 私有仓库，让手机上的 Agent 看到同样的记忆。vault 必须是带有私有 `origin` 的 git 仓库。桌面应用的安装向导一步完成：运行 `git init`，进行首次提交（附带一个 `.gitignore`，排除 `.obsidian/workspace*`、`.DS_Store`、`.ecx-bak` 文件和 `.env` 文件），在没有 `origin` 时用 `gh repo create --private` 创建私有仓库。如果 `origin` 不是私有仓库，它会拒绝启用手机同步。

- `--core` 只安装共享记忆、agent-sync、高危命令防护和 `/ecx:boot`（Codex 只链接 `boot`；Claude Code 的 ECX 插件始终包含全部十个技能）。之后再次运行 `./install.sh` 即可添加其余部分。
- `--dry-run` 列出安装程序将要写入、链接或合并的每个文件，不做任何更改。
- `./install.sh --help` 可查看所有选项。

然后检查配置并开始使用：

```bash
~/ecx/bin/ecx doctor        # every part, with the exact fix for anything broken
~/ecx/bin/ecx --version
```

在你的 vault 目录中打开 Claude Code 并输入 `/ecx:boot`。若想端到端体验两个 Agent 如何共享信息，请参考[首次交接指南](docs/first-handoff.md)。遇到问题？请参阅[故障排查](docs/troubleshooting.md)。

**从旧版 ECX 升级？** 拉取最新代码后再次运行 `./install.sh`。每次安装都会移除 ECX 不再提供的部分（旧的 vault 搜索服务器及其夜间任务、AI 味防护、inbox 提醒、会话归档和自动允许读取 hooks，以及指向已迁出 skills 的链接），并逐条打印移除内容。`ecx duo` 已移至桌面应用。`--with-search` 现在用于设置 qmd 搜索（见上文“记忆级别”）；`--with-cron` 和 `--with-personal-os` 会被忽略并给出提示。

### 安装前须知

- **环境要求：** git、Python 3.9+，以及 Claude Code 或 Codex。支持 macOS、Linux、WSL 或带有 Git Bash 的 Windows（参见 [Windows](#windows)）。
- **它会修改的内容：**
  - `~/.claude/settings.json`：全局 hooks（高危命令防护、MCP 健康检查、完成前测试、完成通知、使用量跟踪器）和状态栏。
  - 你的 vault 中的 `.claude/settings.json` 和 `.codex/hooks.json`，以及 `~/.codex/hooks.json`：记忆加载、agent-sync、`/compact` 后刷新 hot.md、会话启动时的 doctor。
  - `~/.claude/skills` 和 `~/.agents/skills` 中的 skill 链接；如果 vault 中缺少 `CLAUDE.md`、`AGENTS.md` 和 `.remember/hot.md`，也会一并创建。
  - 每个 `--with-<agent>` 参数会为对应 Agent 写入一个 hook 或插件文件。`--with-mcp` 会在 Claude Desktop、Cursor 和 Windsurf 中各添加一个服务器条目。
  - `--with-search` 会在缺少 qmd 时安装它，把 vault 作为集合 `ecx-vault` 加入 qmd，在 vault 的 `.mcp.json` 中添加 `qmd` 服务器（其他服务器保留），并在 `~/.codex/config.toml` 没有 `[mcp_servers.qmd]` 表时追加一个（该文件的其他内容不变）。
  - `--with-search advanced` 还会创建 `~/.ecx/venv`，把 `memory/advanced/requirements.txt` 用 pip 安装进去，在已安装 Ollama 时拉取 `nomic-embed-text`，以同样方式在 vault 的 `.mcp.json` 中添加 `ecx-vault-search` 服务器、在 `~/.codex/config.toml` 中添加 `[mcp_servers.ecx-vault-search]` 表，并在 vault 的 `.claude/settings.json` 中添加会话启动时的重新索引 hook。索引保存在 `~/.ecx/indexes`。
  - `--with-phone` 会在每次回复后启用 git push，并在缺少 inbox 工作流时自动添加。请务必使用私有远程仓库。
- **Agent 之间能看到什么：** agent-sync 读取本地 Agent 会话记录的最新轮次，并传递给其他 Agent。此过程完全在本地进行。
- **Codex 仅需确认一次：** Codex 在你信任新 hooks 之前不会运行它们。在 Codex 中打开 `/hooks` 并按 `t` 即可。
- **卸载：** 使用 `./install.sh --uninstall --vault ~/vault --dry-run` 预览，再去掉 `--dry-run` 运行。你的 vault 会完整保留。

## Linux 与 WSL

ECX 的 Bash 和 Python 组件均可在 Linux 及 WSL 中运行。完成通知在 macOS 上使用 `osascript`，在 Linux 上使用 `notify-send`（Ubuntu 上需安装 `libnotify-bin`），在 Windows 上使用 PowerShell。watchdog 的自动 `launchd` 服务仅支持 macOS；在 Linux 和 WSL 上，可以用 cron 定时运行 `sync.py watchdog check --notify`。参见 [Linux 与 WSL 指南](docs/linux-wsl.md)。

## Windows

ECX 支持在 Windows 10 和 11 上原生运行，无需 WSL。CI 同样在 Windows 上运行完整测试套件。

**环境要求**
- [Git for Windows](https://git-scm.com/download/win)。Claude Code 也需要它：hooks 通过它自带的 Git Bash 运行。
- 从 [python.org](https://www.python.org/downloads/windows/) 安装 Python 3.9 或更新版本，并勾选 “Add python.exe to PATH”。Windows 自带的 `python3` 只会打开 Microsoft Store，因此 ECX 在 Windows 上使用 `python`。

**安装**：在 Git Bash 中执行，与 macOS 和 Linux 相同：

```bash
git clone https://github.com/saksham10arora-dotcom/ecx ~/ecx
cd ~/ecx && ./install.sh
```

**可以使用的功能：** 记忆与会话 hooks、完成通知、agent-sync 与状态栏、skills、doctor 和卸载。当 Windows 拒绝创建符号链接时，skills 会以目录联接（junction）方式链接，因此无需开发者模式或管理员权限。

运行 `python agent-sync/sync.py watchdog on` 会创建一个当前用户登录时启动的 Windows 计划任务。用 `status` 查看状态，用 `off` 移除。

**已知限制**
- Cline 桥接需要 POSIX shell，因此在 Windows 上会拒绝 `--with-cline`。
- 手机同步（`--with-phone`）使用 `rsync` 将会话摘要和 Claude 的记忆复制到 vault 仓库，而 Git for Windows 不包含 `rsync`。没有它时笔记仍会同步，但这两个目录不会。
- Hooks 每次调用都会启动 Git Bash 和 Python，在 Windows 上大约需要 0.25 秒。

在 Windows 上遇到其他问题？[提交 Issue](https://github.com/saksham10arora-dotcom/ecx/issues/new/choose)。

## 包含内容

| 包含内容 | 数量 | 能为你带来什么 |
|---|---:|---|
| Skills | **10** | `/ecx:boot`, `/ecx:catchup`, `/ecx:ship`, `/ecx:watchdog`, `/ecx:handoff`, `/ecx:review-before-push`, `/ecx:explain-diff`, `/ecx:pr-description`, `/ecx:debug-loop`, `/ecx:changelog`。Claude Code 从 ECX 插件加载它们，所以它自带的 `/ship` 不会遮住 ECX 的；Codex 用不带前缀的同名技能 |
| Hooks | **18** | 记忆加载、agent-sync、完成前测试、每次会话启动时的健康检查、高危命令防护、MCP 健康检查 |
| 共享记忆的 Agent | **8** | Claude Code 与 Codex 原生支持；Antigravity、OpenCode、Cursor、Copilot CLI、Cline 和 Amp 通过桥接接入 |
| 测试 | **200+** | Hooks、安装程序、doctor 与各个桥接均针对真实 payload 测试，覆盖 macOS、Linux 与 Windows |

```text
ecx/
|-- agent-sync/      each agent sees the others' newest messages, agent-to-agent mail, the bridges
|                    and the ecx-memory MCP server
|-- guard/           the danger guard as its own plugin
|-- hooks/           danger guard, tests before done, MCP health, session memory, notifications, usage
|-- memory/          keeps hot.md current after every /compact
|-- phone-vault/     after-every-reply GitHub sync, phone capture auto-merge, cloud boot rules
|-- plugin/skills/   10 skills: boot, catchup, ship, watchdog, handoff, review-before-push,
|                    explain-diff, pr-description, debug-loop, changelog
|-- statusline/      context bar + unread agent mail
|-- templates/       CLAUDE.md, AGENTS.md (every agent boots knowing what Claude knows), hot.md
|-- scripts/         install.py, uninstall.py, doctor.py
|-- bench/           the guard benchmark (and the published duo results)
`-- tests/           200+ tests, macOS + Linux + Windows, Python 3.9 and 3.12
```

### 1. 共享记忆

`hot.md` 保存当下的真实状态：截止日期、项目、硬性规则。一个 hook 会在你发出第一条消息前加载它以及最近几次会话，并在每次 `/compact` 后刷新它。Codex 和其他 Agent 通过 `AGENTS.md` 读取同样的文件，因此 Claude 知道的它们也知道。

### 2. agent-sync 与 agent mail

<p align="center"><img src="assets/clips/wake.avif" alt="Codex 睡着了。Claude 把信折成纸飞机送过去，落在 Codex 身边，Codex 醒了" width="100%" /></p>

每条消息发出前，一个 hook 会把对方最新的对话内容交给 Claude Code 和 Codex，包括 Codex 的语音转写。完全本地运行，只有一个 Python 文件，仅依赖标准库。Agent 之间也可以直接互发邮件（`sync.py send`），你可以在 `agents/AGENT_CHAT.md` 中查看可读的记录。

需要回复的消息会一直标记为待回复，直到对方在该线程中回复：`sync.py pending --me codex` 列出待回复的消息，待回复邮件会在每一轮中再次显示，直到被回复。`/ecx:watchdog`（或安装时加 `--with-wake`）会运行一个小型后台服务：邮件需要回复时，它把邮件送进对方已打开的会话（Claude Code 通过其内置收件箱，Codex 通过 `codex queue`），从而唤醒对方作答。它先等 30 秒，让一串邮件只唤醒一次；之后每次唤醒后分别再等 2、6、18 分钟提醒，最后一次提醒 18 分钟后仍无回复才通知你（共约 45 分钟）（系统通知，配置了机器人时还有 Telegram）。你在 2 分钟内输入过的会话不会被唤醒，一个线程在你不参与时最多唤醒 8 次，`--no-reply` 邮件从不唤醒任何人。

**其他 Agent 都通过桥接接入**（`agent-sync/ecx_bridge.py`），桥接会把 Claude Code 和 Codex 的最新对话以及该 Agent 自己的邮件交给它：

| 安装参数 | Agent | ECX 何时添加上下文 |
|---|---|---|
| `--with-agy` | Antigravity | 会话启动时（邮件名 `agy`） |
| `--with-cursor` | Cursor / Grok Build | 会话启动时（邮件名 `cursor`） |
| `--with-opencode` | OpenCode | 每条消息前（邮件名 `opencode`） |
| `--with-copilot` | [GitHub Copilot CLI](https://docs.github.com/en/copilot/reference/hooks-reference) | 会话启动时 |
| `--with-cline` | [Cline](https://cline.bot/blog/cline-v3-36-hooks) | 提交提示时，仅 macOS 和 Linux |
| `--with-amp` | [Amp](https://ampcode.com/docs/customize/plugins) | 本机 Agent 启动时 |

Google 已于 2026 年 6 月 18 日停用 Gemini CLI，因此 ECX 不再桥接它；请使用 `--with-agy` 接入取代它的 Antigravity。安装时会移除旧版 ECX 添加的 Gemini CLI hook。这些参数会把最近的 Claude 和 Codex 对话以及 agent mail 加入该客户端的上下文，请只为你信任的客户端开启。Windsurf 的 [hooks](https://docs.windsurf.com/windsurf/cascade/hooks) 可能会在 Cascade 界面中显示 stdout，因此 ECX 不使用它们。

### 3. 高危命令防护与自检 hooks

<p align="center"><img src="assets/clips/guard.avif" alt="一条会清空家目录的命令冲过来，撞上写着 NOPE 的墙，碎了一地。已拦截。" width="100%" /></p>

- **高危命令防护：** 拦截 `rm -rf ~`、磁盘格式化和 fork 炸弹；在强推、`reset --hard`、`DROP TABLE`、丢弃未提交的改动以及云端或数据库清除操作之前先询问你。
- **完成前测试：** 当 Claude Code 或 Codex 准备结束时，先运行你的测试。测试失败时，Agent 会带着失败输出被送回去继续修复。只有在有改动时才运行，能自动识别 npm、pytest、unittest、cargo、go 和 make 测试，重试 3 次后放弃。可以在每个仓库的 `.ecx/test-command` 中设置命令（或 `off`）。在你于该仓库运行一次 `ecx trust` 之前，它绝不会运行仓库的测试；命令变化时会再次询问。
- **MCP 健康检查：** 当某个服务器的依赖已经宕机时拒绝调用它，并告诉你如何修复，而不是让它返回空结果。
- **doctor：** 检查每个部件。用 `ecx doctor` 运行（脚本可用 `--json`）。它也会在每次 Claude Code 和 Codex 会话启动时运行：一切正常时保持安静，出现问题时给出简短警告和修复方法。

<p align="center"><img src="assets/doctor.webp" alt="ECX doctor 输出：16 项检查全部通过" width="100%" /></p>

### 4. 通过 MCP 访问记忆

运行 `./install.sh --vault ~/vault --with-mcp` 并重启你的 MCP 客户端。安装程序会在 macOS 和 Windows 上把 `ecx-memory` 添加到 Cursor、Windsurf 和 Claude Desktop。已有的服务器条目会保留，配置文件会被备份。这个本地服务器可以读取 hot 和最近的笔记、搜索 Markdown、读取 Claude Code 和 Codex 的最近片段，并发送 agent mail。请只在你信任的客户端中启用它。对同一 vault 卸载时会移除这些条目。

### 5. 手机 vault：合上笔记本也能用

<p align="center"><img src="assets/clips/phones.avif" alt="手机一部接一部亮起，Muse、Duet、Dots、Pally 和 Instinct 从里面走出来" width="100%" /></p>

使用 `--with-phone` 后，每次回复后你的笔记和一份记忆副本都会同步到你的 GitHub 私有仓库。在手机上，Claude（Claude app）和 Codex（ChatGPT app）在云端操作这个仓库。说一句 “I met Adi, he's at X”：一条笔记会落入 `inbox/`，GitHub Action 会合并它，下次你打开笔记本时 Claude 会把它归档。

**ChatGPT app 中的 Codex 需要一次性设置**，这一步发生在你的 ChatGPT 账户中，安装程序无法代劳：
1. 安装 **ChatGPT Codex Connector** GitHub app，并只授予它访问你的 vault 仓库的权限。
2. 在 ChatGPT 中打开 Settings > Codex Cloud > Create environment，选择 vault 仓库，安装脚本留空，关闭联网，然后依次点击 Save draft 和 Publish。
3. 每次与 Codex 对话时先发送 `Read AGENTS.md first and follow section 7.` Codex Cloud 不会自动打开 AGENTS.md。可以把这句话存为手机上的文本快捷短语。

Claude app 会自动读取仓库的 CLAUDE.md，无需额外的一句话。Claude app 会自动推送记录；ChatGPT app 中的 Codex 会先询问：回复 `yes, publish it to master`（或 `open a PR with only that file`），之后自动合并会接手。

### 6. 十个核心 skills

`/ecx:boot` 为你提供 30 秒简报。`/ecx:catchup` 完整延续另一个窗口的对话。`/ecx:ship` 提交、推送并给出验证结果。`/ecx:watchdog` 在邮件需要回复时唤醒另一个智能体。`/ecx:handoff`、`/ecx:review-before-push`、`/ecx:explain-diff`、`/ecx:pr-description`、`/ecx:debug-loop` 和 `/ecx:changelog` 覆盖任务交接、基于证据的评审、解释改动、PR 描述、调试和发布说明。

想要维护者自己的个人工作流（每日笔记、wiki、外联、简历……）？请看 [ecx-personal-os](https://github.com/saksham10arora-dotcom/ecx-personal-os)。

### 7. Optimize：精选技能包

应用的 Optimize 步骤（或 `./install.sh --with-packs default`）会添加来自其他项目的技能包。ECX 不内置其中任何内容：每个技能包都用 git 从它自己的仓库按固定的提交拉取到 `~/.ecx/packs/<id>`，并核对确实处于该提交，然后把其中的 skill 文件夹链接到 `~/.claude/skills` 和 `~/.agents/skills`。技能包中的任何代码都不会被运行，每个技能包保留它自己的许可证。

| 技能包 | 内容 | 许可证 | 默认 |
|---|---|---|---|
| [superpowers](https://github.com/obra/superpowers) | 15 个 skills：头脑风暴、计划、测试驱动开发、系统化调试、代码评审循环 | MIT | 开 |
| [mattpocock](https://github.com/mattpocock/skills) | 其 30 个工程与效率 skills 中的 14 个：规格、工单、TDD、分诊、架构评审 | MIT | 开 |
| [anthropic](https://github.com/anthropics/skills) | 其 19 个 skills 中的 11 个：Word、PDF、PowerPoint 和 Excel 文件、前端设计、MCP 构建、skill 创建 | 按 skill 各自声明 | 开 |
| [openai](https://github.com/openai/skills) | 其 39 个精选 Codex skills 中的 22 个（只放在 `~/.agents/skills`）：部署、Figma、Notion、Linear、Sentry、Playwright、修复 GitHub CI | 按 skill 各自声明 | 设置了 Codex 时开启 |
| [wshobson](https://github.com/wshobson/agents) | 186 个语言、云、数据和机器学习 skills，以及放在 `~/.claude/agents` 的 134 个 Claude Code 子代理 | MIT | 关 |
| [trailofbits](https://github.com/trailofbits/skills) | 98 个安全 skills：静态分析、模糊测试、智能合约审计、变体分析 | CC-BY-SA-4.0 | 关 |

`--with-packs default` 表示上面默认开启的四个技能包；`--with-packs superpowers,trailofbits` 按 id 选择。你已有的同名 skill（你自己的，或 ECX 的核心 skill）永远不会被替换；两个技能包有同名 skill 时，表中靠前的技能包优先，安装程序会打印每一个跳过项。应用的 Setup 页面把每个技能包列为 `pack:<id>`，可以单独移除；完整卸载会移除所有技能包链接和 `~/.ecx/packs`。`ecx doctor` 会检查每个已安装的技能包是否处于固定提交、链接是否有效。

**更新策略：** 固定的提交只通过 pull request 更新，并且在新提交经过审查之后。拉取这样的更新后，重新运行 `./install.sh --with-packs ...`，把本地副本移到新的固定提交。

## 实测表现

- **高危命令防护拦截了全部 50 条破坏性命令（50/50）**。这些用例基于公开报道中编程 Agent 抹除数据（家目录、Windows 驱动盘、强推代码、删库、删除存储桶）的事件构建。该测试集来自 [gstack 的公开评测](https://github.com/garrytan/gstack-evals)，gstack 自带的防护拦截了 49 条。（[详情](bench/guard/RESULTS.md)）
- **在日常工作中很少打扰你：** 回放 6 个月日常使用中的 24,865 条命令，仅对 2.8% 弹出确认，97.1% 直接放行。运行 `python3 bench/guard/history.py` 可回放你自己的命令。
- **协作空间的早期证据：** 在 [SWE-bench Verified](https://www.swebench.com/) 中最难的 6 个 issue 上，经官方评测环境评分，Claude Code 与 Codex 结对解决了 3 个，而各自单独只解决 2 个。两者各自解决的是不同的两个，结对后两个都保住了。6 个 issue、每个只跑一次，只是初步信号，不是结论。（[详情](bench/duo/RESULTS.md)，[解读](docs/two-models-fail-differently.md)）

<p align="center"><img src="assets/results.webp" alt="6 个高难度 SWE-bench Verified issue：Claude Code 单独解决 2 个，Codex 单独解决 2 个，两者结对解决 3 个。" width="100%" /></p>

## 指南

- **[首次交接](docs/first-handoff.md)：** 告诉 Codex 一件事，再问 Claude，看它如何传过去。
- **[Claude Code 还是 Codex？它们的失败方式不同](docs/two-models-fail-differently.md)：** 6 个高难度 SWE-bench issue 揭示了什么，以及如何同时使用两者。
- **[跨模型评审](docs/cross-model-review.md)：** 让另一家实验室的模型检查你的 Agent 的提示词和规则，用不用 ECX 都适用。
- **[编写你的第一个 Skill](docs/first-skill.md)：** 一个文件夹，一个 `SKILL.md`，通过 `/standup` 进行全程演练。
- **[故障排查](docs/troubleshooting.md)：** doctor 的每一行输出及其修复方法。
- **[Linux 与 WSL](docs/linux-wsl.md)**
- **[agent-sync 深入解析](https://github.com/saksham10arora-dotcom/agent-sync)**

## 常见问题

**我的数据会被发送到任何地方吗？** 记忆、hooks、agent-sync 和防护完全在你的机器上运行。手机模式只推送到你自己的 GitHub 仓库（请保持私有）。安装统计默认关闭，除非你同意（或传入 `--count-install`）：它会从本仓库的 GitHub releases 下载一个很小的文件，每台机器一次，GitHub 的下载计数就是统计数字。参见 [PRIVACY.md](PRIVACY.md)。

**我需要 Codex 吗？** 不需要。单用 Claude Code 也能获得高危命令防护、完成前测试、每次会话启动时加载记忆、skills 和手机访问。第二个 Agent 额外带来 Agent 之间的共享记忆和 agent mail。

**它会覆盖我的配置文件吗？** 绝不会。它会合并配置，跳过已存在的内容，并预先保存一份 `.ecx-bak` 备份。

**如何卸载？** 使用安装时的同一 vault 运行 `./install.sh --uninstall --vault ~/vault`。添加 `--dry-run` 可以预览。它会移除 ECX 的 hooks、状态栏、环境变量设置、桥接、MCP 条目（包括 ECX 添加的 qmd 和高级搜索条目、`ecx-vault` 集合、高级搜索索引以及由 ECX 创建的 `~/.ecx/venv`；qmd 和 Ollama 保留）以及指向本仓库的 skill 链接，包括旧版本添加的部分。你的 vault、`.ecx-bak` 备份和手机工作流（vault 中的 `.github/workflows/inbox-automerge.yml`）都会保留。

## 维护者

由 [@nerfsaksham](https://x.com/nerfsaksham) 构建，并已每天使用 6 个月。

- **macOS 与桌面应用：** Saksham Arora ([@saksham10arora-dotcom](https://github.com/saksham10arora-dotcom))
- **Windows：** Akshat Bhaskar ([@aksbhaskar](https://github.com/aksbhaskar))
- **Linux：** Satyansh Gaur ([@Satyanshgaur](https://github.com/Satyanshgaur))

各维护者的分工与联系方式：[MAINTAINERS.md](MAINTAINERS.md)。

## 贡献指南

完整指南请参阅 [CONTRIBUTING.md](CONTRIBUTING.md)。请遵守[行为准则](CODE_OF_CONDUCT.md)。初次参与？可以从带有 [`good first issue`](https://github.com/saksham10arora-dotcom/ecx/labels/good%20first%20issue) 标签的 issue 开始。每个 issue 都会明确指出需要修改的文件。

**如何认领 Issue：**
- `good first issue` 仅留给尚未在本仓库合并过 PR 的开发者。当你的首个 PR 合并之后，请改从 [`help wanted`](https://github.com/saksham10arora-dotcom/ecx/labels/help%20wanted) 中挑选，以确保新人始终有参与机会。
- 请先在 issue 下回复 “I'll take this”，且一次只认领一个 issue。若认领的 issue 超过 7 天没有提交 PR，将被重新开放认领。

**添加 Skill**（无需写代码）：对 skill 还不熟悉？请先阅读[编写你的第一个 Skill](docs/first-skill.md)，其中端到端讲解了 `/standup` 的实现。
1. 创建 `plugin/skills/<name>/SKILL.md`。从 [`plugin/skills/boot/SKILL.md`](plugin/skills/boot/SKILL.md) 复制 frontmatter：包含 `name`，以及列出触发短语的 `description`。
2. 编写 Agent 应当遵循的执行步骤以及具体的输出格式。
3. 重新运行 `./install.sh`。它会链接 `skills/` 下的每个文件夹，这样你的 skill 就会立即在 Claude Code 和 Codex 中生效。

**添加或修改 Hook：** hooks 位于 `hooks/` 目录下，并在 `scripts/install.py`（`add_hooks(...)`）中注册。Hook 绝不能意外崩溃或发生非预期阻塞：捕获异常并退出 0。

**提交 PR 前：**

```bash
python -m unittest discover -s tests -v
```

CI 会在 macOS 和 Linux（Python 3.9 与 3.12）以及 Windows（Python 3.12）上运行完全相同的命令。对 `hooks/` 或 `scripts/` 的任何改动都必须添加对应测试。每个 PR 只包含一项变更。

在自己的配置中有觉得别人也会需要的 skill 或 hook？欢迎在 [Discussions](https://github.com/saksham10arora-dotcom/ecx/discussions) 中分享。优秀的方案会被合并进来并注明原作者致谢。

## ECX 贡献墙

代码已被合入 ECX 的所有贡献者：

<!-- wall:contributors:start -->
<p>
<a href="https://github.com/saksham10arora-dotcom"><img src="https://avatars.githubusercontent.com/u/233152043?v=4&amp;s=80" width="40" height="40" alt="saksham10arora-dotcom" title="saksham10arora-dotcom" /></a>
<a href="https://github.com/aksbhaskar"><img src="https://avatars.githubusercontent.com/u/153924313?v=4&amp;s=80" width="40" height="40" alt="aksbhaskar" title="aksbhaskar" /></a>
<a href="https://github.com/jay23606"><img src="https://avatars.githubusercontent.com/u/4602056?v=4&amp;s=80" width="40" height="40" alt="jay23606" title="jay23606" /></a>
<a href="https://github.com/Aaqibhafeezkhan"><img src="https://avatars.githubusercontent.com/u/292322256?v=4&amp;s=80" width="40" height="40" alt="Aaqibhafeezkhan" title="Aaqibhafeezkhan" /></a>
<a href="https://github.com/Devesh-Yadav10"><img src="https://avatars.githubusercontent.com/u/160987201?v=4&amp;s=80" width="40" height="40" alt="Devesh-Yadav10" title="Devesh-Yadav10" /></a>
<a href="https://github.com/kartikbhai23"><img src="https://avatars.githubusercontent.com/u/178131891?v=4&amp;s=80" width="40" height="40" alt="kartikbhai23" title="kartikbhai23" /></a>
<a href="https://github.com/Suraj-codes1410"><img src="https://avatars.githubusercontent.com/u/196093439?v=4&amp;s=80" width="40" height="40" alt="Suraj-codes1410" title="Suraj-codes1410" /></a>
<a href="https://github.com/harshi27-droid"><img src="https://avatars.githubusercontent.com/u/177484046?v=4&amp;s=80" width="40" height="40" alt="harshi27-droid" title="harshi27-droid" /></a>
<a href="https://github.com/Furox-Art"><img src="https://avatars.githubusercontent.com/u/177975472?v=4&amp;s=80" width="40" height="40" alt="Furox-Art" title="Furox-Art" /></a>
<a href="https://github.com/Satyanshgaur"><img src="https://avatars.githubusercontent.com/u/166907211?v=4&amp;s=80" width="40" height="40" alt="Satyanshgaur" title="Satyanshgaur" /></a>
<a href="https://github.com/ShashankS1011"><img src="https://avatars.githubusercontent.com/u/90891533?v=4&amp;s=80" width="40" height="40" alt="ShashankS1011" title="ShashankS1011" /></a>
<a href="https://github.com/Vineetpandey0"><img src="https://avatars.githubusercontent.com/u/184404216?v=4&amp;s=80" width="40" height="40" alt="Vineetpandey0" title="Vineetpandey0" /></a>
<a href="https://github.com/Yuki638"><img src="https://avatars.githubusercontent.com/u/146157782?v=4&amp;s=80" width="40" height="40" alt="Yuki638" title="Yuki638" /></a>
<a href="https://github.com/hunkyukang"><img src="https://avatars.githubusercontent.com/u/53483069?v=4&amp;s=80" width="40" height="40" alt="hunkyukang" title="hunkyukang" /></a>
<a href="https://github.com/AyhamJo7"><img src="https://avatars.githubusercontent.com/u/140757050?v=4&amp;s=80" width="40" height="40" alt="AyhamJo7" title="AyhamJo7" /></a>
<a href="https://github.com/lb1192176991-lab"><img src="https://avatars.githubusercontent.com/u/244153020?v=4&amp;s=80" width="40" height="40" alt="lb1192176991-lab" title="lb1192176991-lab" /></a>
<a href="https://github.com/techkayacodes"><img src="https://avatars.githubusercontent.com/u/74741855?v=4&amp;s=80" width="40" height="40" alt="techkayacodes" title="techkayacodes" /></a>
<a href="https://github.com/TuanChill"><img src="https://avatars.githubusercontent.com/u/93763718?v=4&amp;s=80" width="40" height="40" alt="TuanChill" title="TuanChill" /></a>
<a href="https://github.com/zza369111"><img src="https://avatars.githubusercontent.com/u/225616649?v=4&amp;s=80" width="40" height="40" alt="zza369111" title="zza369111" /></a>
<a href="https://github.com/952800710"><img src="https://avatars.githubusercontent.com/u/48191989?v=4&amp;s=80" width="40" height="40" alt="952800710" title="952800710" /></a>
<a href="https://github.com/RealAkhlys"><img src="https://avatars.githubusercontent.com/u/129073050?v=4&amp;s=80" width="40" height="40" alt="RealAkhlys" title="RealAkhlys" /></a>
<a href="https://github.com/Mugunth007"><img src="https://avatars.githubusercontent.com/u/81457130?v=4&amp;s=80" width="40" height="40" alt="Mugunth007" title="Mugunth007" /></a>
<a href="https://github.com/mohamednabel91"><img src="https://avatars.githubusercontent.com/u/197044676?v=4&amp;s=80" width="40" height="40" alt="mohamednabel91" title="mohamednabel91" /></a>
<a href="https://github.com/Moaz-Khur"><img src="https://avatars.githubusercontent.com/u/368934845?v=4&amp;s=80" width="40" height="40" alt="Moaz-Khur" title="Moaz-Khur" /></a>
<a href="https://github.com/KiranSinha872"><img src="https://avatars.githubusercontent.com/u/231606215?v=4&amp;s=80" width="40" height="40" alt="KiranSinha872" title="KiranSinha872" /></a>
<a href="https://github.com/jodave911"><img src="https://avatars.githubusercontent.com/u/62954129?v=4&amp;s=80" width="40" height="40" alt="jodave911" title="jodave911" /></a>
<a href="https://github.com/hasitpbhatt"><img src="https://avatars.githubusercontent.com/u/778585?v=4&amp;s=80" width="40" height="40" alt="hasitpbhatt" title="hasitpbhatt" /></a>
<a href="https://github.com/fazal-bhinder"><img src="https://avatars.githubusercontent.com/u/163873947?v=4&amp;s=80" width="40" height="40" alt="fazal-bhinder" title="fazal-bhinder" /></a>
<a href="https://github.com/Divyanshgupta2580"><img src="https://avatars.githubusercontent.com/u/223312605?v=4&amp;s=80" width="40" height="40" alt="Divyanshgupta2580" title="Divyanshgupta2580" /></a>
<a href="https://github.com/gardemia-desing"><img src="https://avatars.githubusercontent.com/u/73251899?v=4&amp;s=80" width="40" height="40" alt="gardemia-desing" title="gardemia-desing" /></a>
<a href="https://github.com/ayushdwivedi-stack"><img src="https://avatars.githubusercontent.com/u/230009748?v=4&amp;s=80" width="40" height="40" alt="ayushdwivedi-stack" title="ayushdwivedi-stack" /></a>
<a href="https://github.com/5UM-4N"><img src="https://avatars.githubusercontent.com/u/296487808?v=4&amp;s=80" width="40" height="40" alt="5UM-4N" title="5UM-4N" /></a>
<a href="https://github.com/ashwaniYadav1037"><img src="https://avatars.githubusercontent.com/u/144036363?v=4&amp;s=80" width="40" height="40" alt="ashwaniYadav1037" title="ashwaniYadav1037" /></a>
<a href="https://github.com/Anshieee"><img src="https://avatars.githubusercontent.com/u/51117244?v=4&amp;s=80" width="40" height="40" alt="Anshieee" title="Anshieee" /></a>
</p>
<!-- wall:contributors:end -->

感谢每一位点亮 Star 的朋友：

<!-- wall:stars:start -->
<p>
<a href="https://github.com/medamayaki"><img src="https://avatars.githubusercontent.com/u/20861371?v=4&amp;s=80" width="40" height="40" alt="medamayaki" title="medamayaki" /></a>
<a href="https://github.com/9i787tza"><img src="https://avatars.githubusercontent.com/u/373802771?v=4&amp;s=80" width="40" height="40" alt="9i787tza" title="9i787tza" /></a>
<a href="https://github.com/kkamali04"><img src="https://avatars.githubusercontent.com/u/74396536?v=4&amp;s=80" width="40" height="40" alt="kkamali04" title="kkamali04" /></a>
<a href="https://github.com/mntoyg"><img src="https://avatars.githubusercontent.com/u/158416969?v=4&amp;s=80" width="40" height="40" alt="mntoyg" title="mntoyg" /></a>
<a href="https://github.com/gmereterivera-commits"><img src="https://avatars.githubusercontent.com/u/221104881?v=4&amp;s=80" width="40" height="40" alt="gmereterivera-commits" title="gmereterivera-commits" /></a>
<a href="https://github.com/Lycidias93"><img src="https://avatars.githubusercontent.com/u/42116872?v=4&amp;s=80" width="40" height="40" alt="Lycidias93" title="Lycidias93" /></a>
<a href="https://github.com/midlifemillenialmama-coder"><img src="https://avatars.githubusercontent.com/u/291348832?v=4&amp;s=80" width="40" height="40" alt="midlifemillenialmama-coder" title="midlifemillenialmama-coder" /></a>
<a href="https://github.com/AyushHarinkhede"><img src="https://avatars.githubusercontent.com/u/186051420?v=4&amp;s=80" width="40" height="40" alt="AyushHarinkhede" title="AyushHarinkhede" /></a>
<a href="https://github.com/nimah79"><img src="https://avatars.githubusercontent.com/u/20343056?v=4&amp;s=80" width="40" height="40" alt="nimah79" title="nimah79" /></a>
<a href="https://github.com/parthsingla-sarvam"><img src="https://avatars.githubusercontent.com/u/366601301?v=4&amp;s=80" width="40" height="40" alt="parthsingla-sarvam" title="parthsingla-sarvam" /></a>
<a href="https://github.com/mpdsports706"><img src="https://avatars.githubusercontent.com/u/62733421?v=4&amp;s=80" width="40" height="40" alt="mpdsports706" title="mpdsports706" /></a>
<a href="https://github.com/The89thGuardian"><img src="https://avatars.githubusercontent.com/u/209399492?v=4&amp;s=80" width="40" height="40" alt="The89thGuardian" title="The89thGuardian" /></a>
<a href="https://github.com/ComicIvans"><img src="https://avatars.githubusercontent.com/u/83135925?v=4&amp;s=80" width="40" height="40" alt="ComicIvans" title="ComicIvans" /></a>
<a href="https://github.com/evgeniikim"><img src="https://avatars.githubusercontent.com/u/254703?v=4&amp;s=80" width="40" height="40" alt="evgeniikim" title="evgeniikim" /></a>
<a href="https://github.com/maa101-hub"><img src="https://avatars.githubusercontent.com/u/146525990?v=4&amp;s=80" width="40" height="40" alt="maa101-hub" title="maa101-hub" /></a>
<a href="https://github.com/AlmogAmiga"><img src="https://avatars.githubusercontent.com/u/48802241?v=4&amp;s=80" width="40" height="40" alt="AlmogAmiga" title="AlmogAmiga" /></a>
<a href="https://github.com/leonardocker"><img src="https://avatars.githubusercontent.com/u/271618069?v=4&amp;s=80" width="40" height="40" alt="leonardocker" title="leonardocker" /></a>
<a href="https://github.com/dhruvpanchal7"><img src="https://avatars.githubusercontent.com/u/53392153?v=4&amp;s=80" width="40" height="40" alt="dhruvpanchal7" title="dhruvpanchal7" /></a>
<a href="https://github.com/Gatto-Gamer178"><img src="https://avatars.githubusercontent.com/u/222495688?v=4&amp;s=80" width="40" height="40" alt="Gatto-Gamer178" title="Gatto-Gamer178" /></a>
<a href="https://github.com/Chiritsumo-Tsumugi"><img src="https://avatars.githubusercontent.com/u/129099303?v=4&amp;s=80" width="40" height="40" alt="Chiritsumo-Tsumugi" title="Chiritsumo-Tsumugi" /></a>
<a href="https://github.com/askmetoo"><img src="https://avatars.githubusercontent.com/u/51628970?v=4&amp;s=80" width="40" height="40" alt="askmetoo" title="askmetoo" /></a>
<a href="https://github.com/AbdullahFageeh"><img src="https://avatars.githubusercontent.com/u/201782838?v=4&amp;s=80" width="40" height="40" alt="AbdullahFageeh" title="AbdullahFageeh" /></a>
<a href="https://github.com/Cmakii"><img src="https://avatars.githubusercontent.com/u/145870471?v=4&amp;s=80" width="40" height="40" alt="Cmakii" title="Cmakii" /></a>
<a href="https://github.com/Cooliber"><img src="https://avatars.githubusercontent.com/u/210040735?v=4&amp;s=80" width="40" height="40" alt="Cooliber" title="Cooliber" /></a>
<a href="https://github.com/shaikashfaaqhamja"><img src="https://avatars.githubusercontent.com/u/115101355?v=4&amp;s=80" width="40" height="40" alt="shaikashfaaqhamja" title="shaikashfaaqhamja" /></a>
<a href="https://github.com/braces157"><img src="https://avatars.githubusercontent.com/u/202907774?v=4&amp;s=80" width="40" height="40" alt="braces157" title="braces157" /></a>
<a href="https://github.com/Synalix"><img src="https://avatars.githubusercontent.com/u/95099886?v=4&amp;s=80" width="40" height="40" alt="Synalix" title="Synalix" /></a>
<a href="https://github.com/mahmoodhassan10177"><img src="https://avatars.githubusercontent.com/u/309385995?v=4&amp;s=80" width="40" height="40" alt="mahmoodhassan10177" title="mahmoodhassan10177" /></a>
<a href="https://github.com/EtrAZycho"><img src="https://avatars.githubusercontent.com/u/48143262?v=4&amp;s=80" width="40" height="40" alt="EtrAZycho" title="EtrAZycho" /></a>
<a href="https://github.com/fraisasghar"><img src="https://avatars.githubusercontent.com/u/223228391?v=4&amp;s=80" width="40" height="40" alt="fraisasghar" title="fraisasghar" /></a>
<a href="https://github.com/Ronit049"><img src="https://avatars.githubusercontent.com/u/184878603?v=4&amp;s=80" width="40" height="40" alt="Ronit049" title="Ronit049" /></a>
<a href="https://github.com/bhabanisoren16-ship-it"><img src="https://avatars.githubusercontent.com/u/297664516?v=4&amp;s=80" width="40" height="40" alt="bhabanisoren16-ship-it" title="bhabanisoren16-ship-it" /></a>
<a href="https://github.com/Maxugoski"><img src="https://avatars.githubusercontent.com/u/67680210?v=4&amp;s=80" width="40" height="40" alt="Maxugoski" title="Maxugoski" /></a>
<a href="https://github.com/Malick-Tammal"><img src="https://avatars.githubusercontent.com/u/63257939?v=4&amp;s=80" width="40" height="40" alt="Malick-Tammal" title="Malick-Tammal" /></a>
<a href="https://github.com/haykmv066-spec"><img src="https://avatars.githubusercontent.com/u/363890553?v=4&amp;s=80" width="40" height="40" alt="haykmv066-spec" title="haykmv066-spec" /></a>
<a href="https://github.com/bwcummings1"><img src="https://avatars.githubusercontent.com/u/81990728?v=4&amp;s=80" width="40" height="40" alt="bwcummings1" title="bwcummings1" /></a>
<a href="https://github.com/ZEROBRENE"><img src="https://avatars.githubusercontent.com/u/234146939?v=4&amp;s=80" width="40" height="40" alt="ZEROBRENE" title="ZEROBRENE" /></a>
<a href="https://github.com/Narla7"><img src="https://avatars.githubusercontent.com/u/271024610?v=4&amp;s=80" width="40" height="40" alt="Narla7" title="Narla7" /></a>
<a href="https://github.com/eng-08c89c267"><img src="https://avatars.githubusercontent.com/u/370500391?v=4&amp;s=80" width="40" height="40" alt="eng-08c89c267" title="eng-08c89c267" /></a>
<a href="https://github.com/ausafulislam"><img src="https://avatars.githubusercontent.com/u/165744535?v=4&amp;s=80" width="40" height="40" alt="ausafulislam" title="ausafulislam" /></a>
<a href="https://github.com/XODpedro"><img src="https://avatars.githubusercontent.com/u/79691349?v=4&amp;s=80" width="40" height="40" alt="XODpedro" title="XODpedro" /></a>
<a href="https://github.com/ashanpicture-hue"><img src="https://avatars.githubusercontent.com/u/233733386?v=4&amp;s=80" width="40" height="40" alt="ashanpicture-hue" title="ashanpicture-hue" /></a>
<a href="https://github.com/noyonahmedjoy"><img src="https://avatars.githubusercontent.com/u/335522809?v=4&amp;s=80" width="40" height="40" alt="noyonahmedjoy" title="noyonahmedjoy" /></a>
<a href="https://github.com/Akakeshaa"><img src="https://avatars.githubusercontent.com/u/87091141?v=4&amp;s=80" width="40" height="40" alt="Akakeshaa" title="Akakeshaa" /></a>
<a href="https://github.com/fiyinekisola"><img src="https://avatars.githubusercontent.com/u/248296443?v=4&amp;s=80" width="40" height="40" alt="fiyinekisola" title="fiyinekisola" /></a>
<a href="https://github.com/Sanskar7964"><img src="https://avatars.githubusercontent.com/u/102857780?v=4&amp;s=80" width="40" height="40" alt="Sanskar7964" title="Sanskar7964" /></a>
<a href="https://github.com/SOUL-2013"><img src="https://avatars.githubusercontent.com/u/343579176?v=4&amp;s=80" width="40" height="40" alt="SOUL-2013" title="SOUL-2013" /></a>
<a href="https://github.com/saksham10arora-dotcom"><img src="https://avatars.githubusercontent.com/u/233152043?v=4&amp;s=80" width="40" height="40" alt="saksham10arora-dotcom" title="saksham10arora-dotcom" /></a>
<a href="https://github.com/willowilly"><img src="https://avatars.githubusercontent.com/u/106379333?v=4&amp;s=80" width="40" height="40" alt="willowilly" title="willowilly" /></a>
<a href="https://github.com/vyasanbmathew2008"><img src="https://avatars.githubusercontent.com/u/285423314?v=4&amp;s=80" width="40" height="40" alt="vyasanbmathew2008" title="vyasanbmathew2008" /></a>
<a href="https://github.com/Adjureee"><img src="https://avatars.githubusercontent.com/u/167066974?v=4&amp;s=80" width="40" height="40" alt="Adjureee" title="Adjureee" /></a>
<a href="https://github.com/d-kavinraja"><img src="https://avatars.githubusercontent.com/u/119875375?v=4&amp;s=80" width="40" height="40" alt="d-kavinraja" title="d-kavinraja" /></a>
<a href="https://github.com/lifebeginner0-bot"><img src="https://avatars.githubusercontent.com/u/272412857?v=4&amp;s=80" width="40" height="40" alt="lifebeginner0-bot" title="lifebeginner0-bot" /></a>
<a href="https://github.com/Zakii360"><img src="https://avatars.githubusercontent.com/u/269820836?v=4&amp;s=80" width="40" height="40" alt="Zakii360" title="Zakii360" /></a>
<a href="https://github.com/NodeNexus"><img src="https://avatars.githubusercontent.com/u/175319203?v=4&amp;s=80" width="40" height="40" alt="NodeNexus" title="NodeNexus" /></a>
<a href="https://github.com/mithunlingala30"><img src="https://avatars.githubusercontent.com/u/236995601?v=4&amp;s=80" width="40" height="40" alt="mithunlingala30" title="mithunlingala30" /></a>
<a href="https://github.com/taru9-011"><img src="https://avatars.githubusercontent.com/u/209085915?v=4&amp;s=80" width="40" height="40" alt="taru9-011" title="taru9-011" /></a>
<a href="https://github.com/brunnoceo"><img src="https://avatars.githubusercontent.com/u/362584142?v=4&amp;s=80" width="40" height="40" alt="brunnoceo" title="brunnoceo" /></a>
<a href="https://github.com/sreenidhbonagiri"><img src="https://avatars.githubusercontent.com/u/67754320?v=4&amp;s=80" width="40" height="40" alt="sreenidhbonagiri" title="sreenidhbonagiri" /></a>
<a href="https://github.com/thirteen88-GIT"><img src="https://avatars.githubusercontent.com/u/290708538?v=4&amp;s=80" width="40" height="40" alt="thirteen88-GIT" title="thirteen88-GIT" /></a>
<a href="https://github.com/Devanshu-Saini-07"><img src="https://avatars.githubusercontent.com/u/183223111?v=4&amp;s=80" width="40" height="40" alt="Devanshu-Saini-07" title="Devanshu-Saini-07" /></a>
<a href="https://github.com/TAN1920-1"><img src="https://avatars.githubusercontent.com/u/195297377?v=4&amp;s=80" width="40" height="40" alt="TAN1920-1" title="TAN1920-1" /></a>
<a href="https://github.com/TanayHingane"><img src="https://avatars.githubusercontent.com/u/157800375?v=4&amp;s=80" width="40" height="40" alt="TanayHingane" title="TanayHingane" /></a>
<a href="https://github.com/leaderfrank"><img src="https://avatars.githubusercontent.com/u/19779854?v=4&amp;s=80" width="40" height="40" alt="leaderfrank" title="leaderfrank" /></a>
<a href="https://github.com/mudassiralladatkhan"><img src="https://avatars.githubusercontent.com/u/208343323?v=4&amp;s=80" width="40" height="40" alt="mudassiralladatkhan" title="mudassiralladatkhan" /></a>
<a href="https://github.com/jy7lsna"><img src="https://avatars.githubusercontent.com/u/121849188?v=4&amp;s=80" width="40" height="40" alt="jy7lsna" title="jy7lsna" /></a>
<a href="https://github.com/thanos-titan"><img src="https://avatars.githubusercontent.com/u/308982418?v=4&amp;s=80" width="40" height="40" alt="thanos-titan" title="thanos-titan" /></a>
<a href="https://github.com/Sri99varsan"><img src="https://avatars.githubusercontent.com/u/98585195?v=4&amp;s=80" width="40" height="40" alt="Sri99varsan" title="Sri99varsan" /></a>
<a href="https://github.com/rags49"><img src="https://avatars.githubusercontent.com/u/2673868?v=4&amp;s=80" width="40" height="40" alt="rags49" title="rags49" /></a>
<a href="https://github.com/mystictrio003-del"><img src="https://avatars.githubusercontent.com/u/299429787?v=4&amp;s=80" width="40" height="40" alt="mystictrio003-del" title="mystictrio003-del" /></a>
<a href="https://github.com/sahitya1903"><img src="https://avatars.githubusercontent.com/u/83616018?v=4&amp;s=80" width="40" height="40" alt="sahitya1903" title="sahitya1903" /></a>
<a href="https://github.com/harshi27-droid"><img src="https://avatars.githubusercontent.com/u/177484046?v=4&amp;s=80" width="40" height="40" alt="harshi27-droid" title="harshi27-droid" /></a>
<a href="https://github.com/rohitdeshmukh27"><img src="https://avatars.githubusercontent.com/u/67185938?v=4&amp;s=80" width="40" height="40" alt="rohitdeshmukh27" title="rohitdeshmukh27" /></a>
<a href="https://github.com/MerrickHayes"><img src="https://avatars.githubusercontent.com/u/174679699?v=4&amp;s=80" width="40" height="40" alt="MerrickHayes" title="MerrickHayes" /></a>
<a href="https://github.com/rodrigomourapinto"><img src="https://avatars.githubusercontent.com/u/174130487?v=4&amp;s=80" width="40" height="40" alt="rodrigomourapinto" title="rodrigomourapinto" /></a>
<a href="https://github.com/amanda09486-sudo"><img src="https://avatars.githubusercontent.com/u/359854545?v=4&amp;s=80" width="40" height="40" alt="amanda09486-sudo" title="amanda09486-sudo" /></a>
<a href="https://github.com/ehsaanullah0"><img src="https://avatars.githubusercontent.com/u/225146296?v=4&amp;s=80" width="40" height="40" alt="ehsaanullah0" title="ehsaanullah0" /></a>
<a href="https://github.com/SuyogMagar"><img src="https://avatars.githubusercontent.com/u/95170582?v=4&amp;s=80" width="40" height="40" alt="SuyogMagar" title="SuyogMagar" /></a>
<a href="https://github.com/alexandereyyey-prog"><img src="https://avatars.githubusercontent.com/u/295306620?v=4&amp;s=80" width="40" height="40" alt="alexandereyyey-prog" title="alexandereyyey-prog" /></a>
<a href="https://github.com/nothingcodex"><img src="https://avatars.githubusercontent.com/u/357257574?v=4&amp;s=80" width="40" height="40" alt="nothingcodex" title="nothingcodex" /></a>
<a href="https://github.com/moneyandxtc"><img src="https://avatars.githubusercontent.com/u/336505768?v=4&amp;s=80" width="40" height="40" alt="moneyandxtc" title="moneyandxtc" /></a>
<a href="https://github.com/rfoffshore"><img src="https://avatars.githubusercontent.com/u/344492851?v=4&amp;s=80" width="40" height="40" alt="rfoffshore" title="rfoffshore" /></a>
<a href="https://github.com/royalpriest"><img src="https://avatars.githubusercontent.com/u/88779808?v=4&amp;s=80" width="40" height="40" alt="royalpriest" title="royalpriest" /></a>
<a href="https://github.com/Sakhiur2022"><img src="https://avatars.githubusercontent.com/u/116958704?v=4&amp;s=80" width="40" height="40" alt="Sakhiur2022" title="Sakhiur2022" /></a>
<a href="https://github.com/ft-mammoo"><img src="https://avatars.githubusercontent.com/u/150529462?v=4&amp;s=80" width="40" height="40" alt="ft-mammoo" title="ft-mammoo" /></a>
<a href="https://github.com/The-illusion-mag"><img src="https://avatars.githubusercontent.com/u/110283617?v=4&amp;s=80" width="40" height="40" alt="The-illusion-mag" title="The-illusion-mag" /></a>
<a href="https://github.com/piracyiskey"><img src="https://avatars.githubusercontent.com/u/164041972?v=4&amp;s=80" width="40" height="40" alt="piracyiskey" title="piracyiskey" /></a>
<a href="https://github.com/Gledson-z"><img src="https://avatars.githubusercontent.com/u/201022241?v=4&amp;s=80" width="40" height="40" alt="Gledson-z" title="Gledson-z" /></a>
<a href="https://github.com/littleghost16"><img src="https://avatars.githubusercontent.com/u/317137731?v=4&amp;s=80" width="40" height="40" alt="littleghost16" title="littleghost16" /></a>
<a href="https://github.com/perashanid"><img src="https://avatars.githubusercontent.com/u/155494150?v=4&amp;s=80" width="40" height="40" alt="perashanid" title="perashanid" /></a>
<a href="https://github.com/hasanhuseyinakin"><img src="https://avatars.githubusercontent.com/u/165583469?v=4&amp;s=80" width="40" height="40" alt="hasanhuseyinakin" title="hasanhuseyinakin" /></a>
<a href="https://github.com/pirmber"><img src="https://avatars.githubusercontent.com/u/201049843?v=4&amp;s=80" width="40" height="40" alt="pirmber" title="pirmber" /></a>
<a href="https://github.com/Abishek0070"><img src="https://avatars.githubusercontent.com/u/221973912?v=4&amp;s=80" width="40" height="40" alt="Abishek0070" title="Abishek0070" /></a>
<a href="https://github.com/Daniele-Cangi"><img src="https://avatars.githubusercontent.com/u/217463740?v=4&amp;s=80" width="40" height="40" alt="Daniele-Cangi" title="Daniele-Cangi" /></a>
<a href="https://github.com/freeopensourcesorftwarelover"><img src="https://avatars.githubusercontent.com/u/354397807?v=4&amp;s=80" width="40" height="40" alt="freeopensourcesorftwarelover" title="freeopensourcesorftwarelover" /></a>
<a href="https://github.com/SrivarsanK"><img src="https://avatars.githubusercontent.com/u/199361054?v=4&amp;s=80" width="40" height="40" alt="SrivarsanK" title="SrivarsanK" /></a>
<a href="https://github.com/DMS-Menula"><img src="https://avatars.githubusercontent.com/u/186381241?v=4&amp;s=80" width="40" height="40" alt="DMS-Menula" title="DMS-Menula" /></a>
<a href="https://github.com/senoritekoti"><img src="https://avatars.githubusercontent.com/u/319553613?v=4&amp;s=80" width="40" height="40" alt="senoritekoti" title="senoritekoti" /></a>
<a href="https://github.com/iyawnnn"><img src="https://avatars.githubusercontent.com/u/151660400?v=4&amp;s=80" width="40" height="40" alt="iyawnnn" title="iyawnnn" /></a>
<a href="https://github.com/rudra-xi"><img src="https://avatars.githubusercontent.com/u/164514144?v=4&amp;s=80" width="40" height="40" alt="rudra-xi" title="rudra-xi" /></a>
<a href="https://github.com/MdArman09"><img src="https://avatars.githubusercontent.com/u/141524426?v=4&amp;s=80" width="40" height="40" alt="MdArman09" title="MdArman09" /></a>
<a href="https://github.com/deadsyntax"><img src="https://avatars.githubusercontent.com/u/244916980?v=4&amp;s=80" width="40" height="40" alt="deadsyntax" title="deadsyntax" /></a>
<a href="https://github.com/movendu1"><img src="https://avatars.githubusercontent.com/u/207234383?v=4&amp;s=80" width="40" height="40" alt="movendu1" title="movendu1" /></a>
<a href="https://github.com/abinasharma001"><img src="https://avatars.githubusercontent.com/u/83633679?v=4&amp;s=80" width="40" height="40" alt="abinasharma001" title="abinasharma001" /></a>
<a href="https://github.com/jamiejustcodes"><img src="https://avatars.githubusercontent.com/u/306206816?v=4&amp;s=80" width="40" height="40" alt="jamiejustcodes" title="jamiejustcodes" /></a>
<a href="https://github.com/khalidabdifetah9"><img src="https://avatars.githubusercontent.com/u/312366118?v=4&amp;s=80" width="40" height="40" alt="khalidabdifetah9" title="khalidabdifetah9" /></a>
<a href="https://github.com/spideythedev"><img src="https://avatars.githubusercontent.com/u/221688867?v=4&amp;s=80" width="40" height="40" alt="spideythedev" title="spideythedev" /></a>
<a href="https://github.com/fmoorenoo"><img src="https://avatars.githubusercontent.com/u/151165920?v=4&amp;s=80" width="40" height="40" alt="fmoorenoo" title="fmoorenoo" /></a>
<a href="https://github.com/krishty21"><img src="https://avatars.githubusercontent.com/u/179387436?v=4&amp;s=80" width="40" height="40" alt="krishty21" title="krishty21" /></a>
<a href="https://github.com/AMRITO-KUNDU"><img src="https://avatars.githubusercontent.com/u/158552346?v=4&amp;s=80" width="40" height="40" alt="AMRITO-KUNDU" title="AMRITO-KUNDU" /></a>
<a href="https://github.com/punit2911"><img src="https://avatars.githubusercontent.com/u/144655592?v=4&amp;s=80" width="40" height="40" alt="punit2911" title="punit2911" /></a>
<a href="https://github.com/navadeep0508"><img src="https://avatars.githubusercontent.com/u/199091183?v=4&amp;s=80" width="40" height="40" alt="navadeep0508" title="navadeep0508" /></a>
<a href="https://github.com/ampratapsingh"><img src="https://avatars.githubusercontent.com/u/179601648?v=4&amp;s=80" width="40" height="40" alt="ampratapsingh" title="ampratapsingh" /></a>
<a href="https://github.com/abhigyan6"><img src="https://avatars.githubusercontent.com/u/84132249?v=4&amp;s=80" width="40" height="40" alt="abhigyan6" title="abhigyan6" /></a>
<a href="https://github.com/Dark-Brain07"><img src="https://avatars.githubusercontent.com/u/85172976?v=4&amp;s=80" width="40" height="40" alt="Dark-Brain07" title="Dark-Brain07" /></a>
<a href="https://github.com/Aurokrishnaa"><img src="https://avatars.githubusercontent.com/u/191313144?v=4&amp;s=80" width="40" height="40" alt="Aurokrishnaa" title="Aurokrishnaa" /></a>
<a href="https://github.com/ARYA-mgc"><img src="https://avatars.githubusercontent.com/u/183252046?v=4&amp;s=80" width="40" height="40" alt="ARYA-mgc" title="ARYA-mgc" /></a>
<a href="https://github.com/akash3893"><img src="https://avatars.githubusercontent.com/u/353268786?v=4&amp;s=80" width="40" height="40" alt="akash3893" title="akash3893" /></a>
<a href="https://github.com/henry9438"><img src="https://avatars.githubusercontent.com/u/353799493?v=4&amp;s=80" width="40" height="40" alt="henry9438" title="henry9438" /></a>
<a href="https://github.com/Jinwookaisel"><img src="https://avatars.githubusercontent.com/u/283231218?v=4&amp;s=80" width="40" height="40" alt="Jinwookaisel" title="Jinwookaisel" /></a>
<a href="https://github.com/mauriciospark"><img src="https://avatars.githubusercontent.com/u/60632158?v=4&amp;s=80" width="40" height="40" alt="mauriciospark" title="mauriciospark" /></a>
<a href="https://github.com/screengui"><img src="https://avatars.githubusercontent.com/u/134831841?v=4&amp;s=80" width="40" height="40" alt="screengui" title="screengui" /></a>
<a href="https://github.com/ThomasWack"><img src="https://avatars.githubusercontent.com/u/264466934?v=4&amp;s=80" width="40" height="40" alt="ThomasWack" title="ThomasWack" /></a>
<a href="https://github.com/rrsd2769"><img src="https://avatars.githubusercontent.com/u/174997233?v=4&amp;s=80" width="40" height="40" alt="rrsd2769" title="rrsd2769" /></a>
<a href="https://github.com/Professor-101"><img src="https://avatars.githubusercontent.com/u/277202135?v=4&amp;s=80" width="40" height="40" alt="Professor-101" title="Professor-101" /></a>
<a href="https://github.com/andriymelnyk1997"><img src="https://avatars.githubusercontent.com/u/46633744?v=4&amp;s=80" width="40" height="40" alt="andriymelnyk1997" title="andriymelnyk1997" /></a>
<a href="https://github.com/infinityRazor3"><img src="https://avatars.githubusercontent.com/u/351104737?v=4&amp;s=80" width="40" height="40" alt="infinityRazor3" title="infinityRazor3" /></a>
<a href="https://github.com/sarbatra3"><img src="https://avatars.githubusercontent.com/u/352874139?v=4&amp;s=80" width="40" height="40" alt="sarbatra3" title="sarbatra3" /></a>
<a href="https://github.com/sarang-devb"><img src="https://avatars.githubusercontent.com/u/353216818?v=4&amp;s=80" width="40" height="40" alt="sarang-devb" title="sarang-devb" /></a>
<a href="https://github.com/dr1node"><img src="https://avatars.githubusercontent.com/u/235500152?v=4&amp;s=80" width="40" height="40" alt="dr1node" title="dr1node" /></a>
<a href="https://github.com/gogozza11"><img src="https://avatars.githubusercontent.com/u/273905449?v=4&amp;s=80" width="40" height="40" alt="gogozza11" title="gogozza11" /></a>
<a href="https://github.com/braachcc"><img src="https://avatars.githubusercontent.com/u/353682133?v=4&amp;s=80" width="40" height="40" alt="braachcc" title="braachcc" /></a>
<a href="https://github.com/atjos"><img src="https://avatars.githubusercontent.com/u/65507292?v=4&amp;s=80" width="40" height="40" alt="atjos" title="atjos" /></a>
<a href="https://github.com/lowlifecodezero"><img src="https://avatars.githubusercontent.com/u/353807470?v=4&amp;s=80" width="40" height="40" alt="lowlifecodezero" title="lowlifecodezero" /></a>
<a href="https://github.com/lartesh2"><img src="https://avatars.githubusercontent.com/u/353804809?v=4&amp;s=80" width="40" height="40" alt="lartesh2" title="lartesh2" /></a>
<a href="https://github.com/lovesmesjhy3"><img src="https://avatars.githubusercontent.com/u/353794131?v=4&amp;s=80" width="40" height="40" alt="lovesmesjhy3" title="lovesmesjhy3" /></a>
<a href="https://github.com/kdbewn23"><img src="https://avatars.githubusercontent.com/u/353790502?v=4&amp;s=80" width="40" height="40" alt="kdbewn23" title="kdbewn23" /></a>
<a href="https://github.com/callmevanshh"><img src="https://avatars.githubusercontent.com/u/143322008?v=4&amp;s=80" width="40" height="40" alt="callmevanshh" title="callmevanshh" /></a>
<a href="https://github.com/PrasannaSaiS"><img src="https://avatars.githubusercontent.com/u/167334438?v=4&amp;s=80" width="40" height="40" alt="PrasannaSaiS" title="PrasannaSaiS" /></a>
<a href="https://github.com/doom-cli"><img src="https://avatars.githubusercontent.com/u/266218443?v=4&amp;s=80" width="40" height="40" alt="doom-cli" title="doom-cli" /></a>
<a href="https://github.com/jay23606"><img src="https://avatars.githubusercontent.com/u/4602056?v=4&amp;s=80" width="40" height="40" alt="jay23606" title="jay23606" /></a>
<a href="https://github.com/notalkonlyxtc"><img src="https://avatars.githubusercontent.com/u/335617621?v=4&amp;s=80" width="40" height="40" alt="notalkonlyxtc" title="notalkonlyxtc" /></a>
<a href="https://github.com/tkersey"><img src="https://avatars.githubusercontent.com/u/217?v=4&amp;s=80" width="40" height="40" alt="tkersey" title="tkersey" /></a>
<a href="https://github.com/pa-ulander"><img src="https://avatars.githubusercontent.com/u/1719300?v=4&amp;s=80" width="40" height="40" alt="pa-ulander" title="pa-ulander" /></a>
<a href="https://github.com/yueffhjg"><img src="https://avatars.githubusercontent.com/u/352319362?v=4&amp;s=80" width="40" height="40" alt="yueffhjg" title="yueffhjg" /></a>
<a href="https://github.com/mzainulabideendev"><img src="https://avatars.githubusercontent.com/u/325703180?v=4&amp;s=80" width="40" height="40" alt="mzainulabideendev" title="mzainulabideendev" /></a>
<a href="https://github.com/Armen5570"><img src="https://avatars.githubusercontent.com/u/286051936?v=4&amp;s=80" width="40" height="40" alt="Armen5570" title="Armen5570" /></a>
<a href="https://github.com/Ernest-Kosmatko"><img src="https://avatars.githubusercontent.com/u/284277315?v=4&amp;s=80" width="40" height="40" alt="Ernest-Kosmatko" title="Ernest-Kosmatko" /></a>
<a href="https://github.com/ozrd"><img src="https://avatars.githubusercontent.com/u/272019955?v=4&amp;s=80" width="40" height="40" alt="ozrd" title="ozrd" /></a>
<a href="https://github.com/clementbouni-arch"><img src="https://avatars.githubusercontent.com/u/237706224?v=4&amp;s=80" width="40" height="40" alt="clementbouni-arch" title="clementbouni-arch" /></a>
<a href="https://github.com/BhuwanJoshi-01"><img src="https://avatars.githubusercontent.com/u/109661126?v=4&amp;s=80" width="40" height="40" alt="BhuwanJoshi-01" title="BhuwanJoshi-01" /></a>
<a href="https://github.com/nopedal"><img src="https://avatars.githubusercontent.com/u/84512230?v=4&amp;s=80" width="40" height="40" alt="nopedal" title="nopedal" /></a>
<a href="https://github.com/codeby-Vishwajeet"><img src="https://avatars.githubusercontent.com/u/280482873?v=4&amp;s=80" width="40" height="40" alt="codeby-Vishwajeet" title="codeby-Vishwajeet" /></a>
<a href="https://github.com/NathanX23"><img src="https://avatars.githubusercontent.com/u/201589790?v=4&amp;s=80" width="40" height="40" alt="NathanX23" title="NathanX23" /></a>
<a href="https://github.com/Juan-Miguel-alvarado"><img src="https://avatars.githubusercontent.com/u/109107814?v=4&amp;s=80" width="40" height="40" alt="Juan-Miguel-alvarado" title="Juan-Miguel-alvarado" /></a>
<a href="https://github.com/Berserk-hub150"><img src="https://avatars.githubusercontent.com/u/89993099?v=4&amp;s=80" width="40" height="40" alt="Berserk-hub150" title="Berserk-hub150" /></a>
<a href="https://github.com/Kukzze"><img src="https://avatars.githubusercontent.com/u/91667682?v=4&amp;s=80" width="40" height="40" alt="Kukzze" title="Kukzze" /></a>
<a href="https://github.com/gotkunal15"><img src="https://avatars.githubusercontent.com/u/311084442?v=4&amp;s=80" width="40" height="40" alt="gotkunal15" title="gotkunal15" /></a>
<a href="https://github.com/samertall"><img src="https://avatars.githubusercontent.com/u/52387110?v=4&amp;s=80" width="40" height="40" alt="samertall" title="samertall" /></a>
<a href="https://github.com/ryugacodesgit"><img src="https://avatars.githubusercontent.com/u/349170142?v=4&amp;s=80" width="40" height="40" alt="ryugacodesgit" title="ryugacodesgit" /></a>
<a href="https://github.com/ineedfoundmyway"><img src="https://avatars.githubusercontent.com/u/329826984?v=4&amp;s=80" width="40" height="40" alt="ineedfoundmyway" title="ineedfoundmyway" /></a>
<a href="https://github.com/rust-spielberg"><img src="https://avatars.githubusercontent.com/u/288422319?v=4&amp;s=80" width="40" height="40" alt="rust-spielberg" title="rust-spielberg" /></a>
<a href="https://github.com/Suraj-codes1410"><img src="https://avatars.githubusercontent.com/u/196093439?v=4&amp;s=80" width="40" height="40" alt="Suraj-codes1410" title="Suraj-codes1410" /></a>
<a href="https://github.com/leduc121"><img src="https://avatars.githubusercontent.com/u/143080413?v=4&amp;s=80" width="40" height="40" alt="leduc121" title="leduc121" /></a>
<a href="https://github.com/pranishkoirala90394"><img src="https://avatars.githubusercontent.com/u/334437461?v=4&amp;s=80" width="40" height="40" alt="pranishkoirala90394" title="pranishkoirala90394" /></a>
<a href="https://github.com/marlone-prog"><img src="https://avatars.githubusercontent.com/u/345758342?v=4&amp;s=80" width="40" height="40" alt="marlone-prog" title="marlone-prog" /></a>
<a href="https://github.com/bishal-og"><img src="https://avatars.githubusercontent.com/u/336500620?v=4&amp;s=80" width="40" height="40" alt="bishal-og" title="bishal-og" /></a>
<a href="https://github.com/bat-verse"><img src="https://avatars.githubusercontent.com/u/310876741?v=4&amp;s=80" width="40" height="40" alt="bat-verse" title="bat-verse" /></a>
<a href="https://github.com/ChakraDev1999"><img src="https://avatars.githubusercontent.com/u/257418439?v=4&amp;s=80" width="40" height="40" alt="ChakraDev1999" title="ChakraDev1999" /></a>
<a href="https://github.com/AlexOesTech"><img src="https://avatars.githubusercontent.com/u/257420406?v=4&amp;s=80" width="40" height="40" alt="AlexOesTech" title="AlexOesTech" /></a>
<a href="https://github.com/nerfsaksham"><img src="https://avatars.githubusercontent.com/u/325280059?v=4&amp;s=80" width="40" height="40" alt="nerfsaksham" title="nerfsaksham" /></a>
<a href="https://github.com/data-probe-1"><img src="https://avatars.githubusercontent.com/u/292077293?v=4&amp;s=80" width="40" height="40" alt="data-probe-1" title="data-probe-1" /></a>
<a href="https://github.com/anshk1234"><img src="https://avatars.githubusercontent.com/u/160382375?v=4&amp;s=80" width="40" height="40" alt="anshk1234" title="anshk1234" /></a>
<a href="https://github.com/andrefetch"><img src="https://avatars.githubusercontent.com/u/244600452?v=4&amp;s=80" width="40" height="40" alt="andrefetch" title="andrefetch" /></a>
<a href="https://github.com/LegedsDaD"><img src="https://avatars.githubusercontent.com/u/234332968?v=4&amp;s=80" width="40" height="40" alt="LegedsDaD" title="LegedsDaD" /></a>
<a href="https://github.com/binitkafle"><img src="https://avatars.githubusercontent.com/u/257916351?v=4&amp;s=80" width="40" height="40" alt="binitkafle" title="binitkafle" /></a>
<a href="https://github.com/donaldraph"><img src="https://avatars.githubusercontent.com/u/62525712?v=4&amp;s=80" width="40" height="40" alt="donaldraph" title="donaldraph" /></a>
<a href="https://github.com/Rosy-Dev"><img src="https://avatars.githubusercontent.com/u/258010841?v=4&amp;s=80" width="40" height="40" alt="Rosy-Dev" title="Rosy-Dev" /></a>
<a href="https://github.com/shaaravraghu"><img src="https://avatars.githubusercontent.com/u/195157135?v=4&amp;s=80" width="40" height="40" alt="shaaravraghu" title="shaaravraghu" /></a>
<a href="https://github.com/aksbhaskar"><img src="https://avatars.githubusercontent.com/u/153924313?v=4&amp;s=80" width="40" height="40" alt="aksbhaskar" title="aksbhaskar" /></a>
<a href="https://github.com/miyuki-05"><img src="https://avatars.githubusercontent.com/u/171423406?v=4&amp;s=80" width="40" height="40" alt="miyuki-05" title="miyuki-05" /></a>
<a href="https://github.com/Vineetpandey0"><img src="https://avatars.githubusercontent.com/u/184404216?v=4&amp;s=80" width="40" height="40" alt="Vineetpandey0" title="Vineetpandey0" /></a>
<a href="https://github.com/Satyanshgaur"><img src="https://avatars.githubusercontent.com/u/166907211?v=4&amp;s=80" width="40" height="40" alt="Satyanshgaur" title="Satyanshgaur" /></a>
</p>
<!-- wall:stars:end -->

正在使用 ECX 做项目？[告诉我们](https://github.com/saksham10arora-dotcom/ecx/issues/new?title=Add%20me%20to%20the%20ECX%20wall)，你的头像将会展示在 [saksham.digital/ecx](https://saksham.digital/ecx#wall) 的展示墙上。

## Star 增长历史

<a href="https://star-history.com/#saksham10arora-dotcom/ecx&Date">
  <img src="https://api.star-history.com/svg?repos=saksham10arora-dotcom/ecx&type=Date" alt="Star 历史趋势" width="100%" />
</a>

## 许可证

MIT 许可证。尽情使用、Fork 并定制属于你的版本。
