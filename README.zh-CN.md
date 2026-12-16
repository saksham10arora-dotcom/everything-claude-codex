<p align="center">
  <img src="assets/hero.png" alt="ECX: everything claude codex. Claude Code 与 Codex 协同工作，共享同一记忆。" width="100%" />
</p>

<p align="center">
  <a href="https://github.com/saksham10arora-dotcom/everything-claude-codex/stargazers"><img src="https://img.shields.io/github/stars/saksham10arora-dotcom/everything-claude-codex?style=flat&color=c2a4ff" alt="Star 数量" /></a>
  <a href="https://github.com/saksham10arora-dotcom/everything-claude-codex/actions/workflows/test.yml"><img src="https://github.com/saksham10arora-dotcom/everything-claude-codex/actions/workflows/test.yml/badge.svg" alt="测试" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="MIT 许可证" /></a>
  <a href="https://claude.ai/plugins/id/2c8401dd-9c00-44a9-a6ad-5a3643bd47d3%40anthropic-plugin-directory?via=directory"><img src="https://img.shields.io/badge/Claude%20plugin%20directory-listed-e8835f" alt="Listed in the Claude plugin directory" /></a>
  <img src="https://img.shields.io/badge/Claude%20Code-supported-e8835f" alt="Claude Code" />
  <img src="https://img.shields.io/badge/Codex-supported-8f73e6" alt="Codex" />
  <img src="https://img.shields.io/badge/python-3.9%2B-3776AB?logo=python&logoColor=white" alt="Python 3.9+" />
  <img src="https://img.shields.io/badge/running%20daily%20on-Claude%20Code%202.1.346%20%C2%B7%20Codex%200.177.1-2ea44f" alt="每日运行于 Claude Code 2.1.346 与 Codex 0.177.1" />
</p>

<p align="center"><a href="README.md">English</a> | 简体中文</p>

# ECX: everything claude codex

<p align="center"><b>支持</b>电脑上的 Claude Code、Codex、Antigravity、Cursor 和 OpenCode，以及手机上的 Claude（Duet）、ChatGPT（Dots）和 Meta AI（Muse）。</p>

<p align="center"><img src="assets/demo.gif" alt="28 秒演示：暗号从 Codex 传递到 Claude，duo 进行盲审规划且表现超越单一 Agent，防护拦截 rm -rf ~" width="100%" /></p>

<sub>通过语音告诉 Codex 的暗号，一分钟后 Claude 无需读取任何文件便能知晓；duo 盲审规划，表现超越单一 Agent；防护拦截 <code>rm -rf ~</code>。</sub>

**让你使用的每一个编程 Agent 共享同一份记忆，两个 Agent 胜过一个。** Claude Code 与 Codex 共享同一份记忆，并能查看彼此的最新消息，你可以在其中一个中开启任务，在另一个中完成，无需重复解释。用 `ecx duo` 让两者同做一个任务：它们先各自盲写计划，再互相检查工作，在 6 个高难度 SWE-bench issue 中解决了 3 个，而各自单独只解决 2 个。Cursor、Antigravity 和 OpenCode 通过桥接加入。每次会话启动时都已了解你和你的项目，高危命令防护会在破坏性命令执行前将其拦截，你的笔记支持语义搜索，合上笔记本后依然可以在手机端继续工作。

这不是一个单纯的 skills pack。它可以与 Superpowers 等扩展包协同运行，而不是取而代之。30 秒即可完成安装。

```text
you talk to either agent  ->  both remember  ->  your notes answer  ->  your phone keeps going
```

| 包含内容 | 数量 | 能为你带来什么 |
|---|---:|---|
| Skills | **20** | `/boot`, `/catchup`, `/ship`, `/daily`, `/weekly`, `/standup`, `/inbox`, `/wiki`, `/video-notes`, `/watchdog`, `/handoff`, `/review-before-push`, `/explain-diff`, `/pr-description`, `/debug-loop`, `/changelog` 等，另有可选的[个人 OS 扩展包](packs/personal-os/)（7 个） |
| Hooks | **21** | 记忆加载、完成前测试、每次会话启动时的健康检查、有效的高危命令防护、MCP 健康检查、AI 味防护 |
| 搜索引擎 | **3** | 语义检索（ChromaDB）、关系图谱检索（LightRAG graph）、图像检索（基于 CLIP 对幻灯片和截图检索） |
| 两个 Agent，共享记忆 | **2** | Claude Code 与 Codex 读取同一份记忆并查看彼此的最新消息 |
| 手机访问 | **1 个仓库** | 以你的 GitHub 私有仓库为桥梁。无需自建服务器，无需安装新 App |
| 健康检查 | **16+ 项** | `doctor` 在每次会话启动时检查各个部件，并给出精准的修复方案 |
| 测试 | **300+ 项** | Hooks、安装程序、doctor 与 duo 均针对真实的 Claude Code payload 进行测试，覆盖 macOS、Linux 与 Windows |

## 实测表现

- **duo 解决了 SWE-bench Verified 中难度最高的 6 个 issue 中的 3 个**，经由官方评测环境评分，Claude Code 单独解决了 2 个，Codex 单独解决了 2 个。两者各自解决的是不同的两个，duo 两个都保住了。（[详情](bench/duo/RESULTS.md)，[解读](docs/two-models-fail-differently.md)）
- **高危命令防护成功拦截了全部 50 条破坏性命令（50/50）**，此前为 24 条。这些测试用例基于公开报道中 Coding Agent 抹除数据（家目录、Windows 驱动盘、强推代码、删库、删除存储桶）的真实事件构建。该测试集来自 [gstack 的公开评测](https://github.com/garrytan/gstack-evals)，gstack 自带的防护拦截了 49 条。（[详情](bench/guard/RESULTS.md)）
- **在日常工作中很少打扰你：** 回放日常使用 6 个月以来的 21,583 条命令，仅对 2.7% 的命令弹出确认，97.2% 的命令无需任何提示直接放行。运行 `python3 bench/guard/history.py` 可回放你自己的历史命令。

## 30 秒安装

**在 Claude Code 中**，仅需一行。高危命令防护立即可用，随后输入 `/ecx:setup`，它会引导你完成其余部分的安装：

```text
/plugin install ecx --marketplace saksham10arora-dotcom/everything-claude-codex
```

**在 Codex 中：**

```bash
codex plugin marketplace add saksham10arora-dotcom/everything-claude-codex
codex plugin add ecx@ecx
```

然后让 Codex 执行 “set up ECX”。

**只想要高危命令防护？** 在 Claude Code 中一行安装，不安装其他任何内容：

```text
/plugin install ecx-guard --marketplace saksham10arora-dotcom/everything-claude-codex
```

ECX 也已上架 [Claude 官方插件目录](https://claude.ai/plugins/id/2c8401dd-9c00-44a9-a6ad-5a3643bd47d3%40anthropic-plugin-directory?via=directory)，其中的 `/ecx:setup` 会引导你按照这里的步骤安装。

**或者在终端中执行：**

```bash
git clone https://github.com/saksham10arora-dotcom/everything-claude-codex ~/ecx
cd ~/ecx && ./install.sh
```

它会询问三个问题（你的笔记存放在何处、你的名字、以及是否将你的安装加入公开统计），随后自动连接所有组件。脚本支持安全地重复运行，绝不会覆盖你的文件，并会对涉及的每个配置文件进行备份。

想从小处开始？`./install.sh --core` 只安装共享记忆、agent-sync、高危命令防护和 `/boot`。之后再次运行 `./install.sh` 即可添加其余部分。

**只用 Claude Code？** 不需要 Codex。单用 Claude Code 也能获得高危命令防护、测试通过才算完成、每次会话启动时加载记忆、`/boot`、`/ship`、`/catchup`、笔记搜索和手机访问。Codex 额外带来 Agent 之间的共享记忆和 duo。

想要安装完整全栈功能？

```bash
./install.sh --vault ~/vault --name Ada --with-search --with-cron --with-phone
```

想先预览安装计划？添加 `--dry-run` 即可列出安装程序将要写入、链接或合并的每个文件，不会对系统进行任何更改。`./install.sh --help` 可查看所有选项。

然后检查配置并开始使用：

```bash
~/ecx/bin/ecx doctor        # every part, with the exact fix for anything broken
~/ecx/bin/ecx --version
```

在你的 vault 目录中打开 Claude Code 并输入 `/boot`。若想端到端体验两个 Agent 如何共享信息，请参考[首次交接指南](docs/first-handoff.md)。遇到问题？请参阅[故障排查](docs/troubleshooting.md)。

### 安装前须知

- **环境要求：** git、Python 3.9+ 以及 Claude Code。Codex 为选装（除 agent-sync 之外的所有功能在没有 Codex 的情况下也能正常运行）。支持 macOS、Linux、WSL 或带有 Git Bash 的 Windows（参见 [Windows](#windows)）。
- **它会修改的内容：**
  - `~/.claude/settings.json`：全局 hooks（高危命令防护、MCP 健康检查、自动允许读取、完成前测试、完成通知、使用量跟踪器）。
  - 你的 vault 目录中的 `.claude/settings.json` 和 `.codex/hooks.json`，以及 `~/.codex/hooks.json`：记忆加载、inbox 提醒、agent-sync、AI 味防护、会话启动时的 doctor。
  - `~/.claude/skills` 和 `~/.agents/skills` 中的 skill 链接，如果你的 vault 中缺少 `CLAUDE.md`、`AGENTS.md` 和 `.remember/hot.md`，也会一并创建。
  - 仅在指定 `--with-search` 时：在 `~/.ecx/venv` 中创建虚拟环境，并在 vault 的 `.mcp.json` 中配置三个 MCP 服务器。
  - `--with-cron` 会添加最多四个定时任务（三个夜间索引任务和一个早间跟踪器检查）。每个 vault 在 `~/.ecx/indexes/` 下都有独立的索引，因此多个 vault 可以分别拥有自己的夜间任务。
  - `--with-phone` 会在每次回复后启用 git push，并在缺少 inbox 工作流时自动添加。请务必使用私有远程仓库。
- **Agent 之间能看到什么：** agent-sync 会读取本地 Claude Code 和 Codex 会话记录的最新对话轮次，并将其传递给另一个 Agent。此过程完全在本地进行，不会离开你的机器。
- **Codex 仅需确认一次：** Codex 在信任 hooks 之前不会运行新的 hook。在 Codex 中打开 `/hooks` 并按 `t` 即可。
- **卸载：** 使用 `./install.sh --uninstall --vault ~/vault --dry-run` 预览更改。去掉 `--dry-run` 再次运行即可移除 ECX 的各项集成。你的 vault 和搜索数据都会完整保留。

如果 ECX 为你节省了时间，欢迎点一个 [star](https://github.com/saksham10arora-dotcom/everything-claude-codex/stargazers)，这能帮助更多人发现它。

## Linux 与 WSL

ECX 的 Bash 和 Python 组件均可在 Linux 及 WSL 中运行。对于原生 Windows，参见 [Windows](#windows)。完成通知 hook 在 macOS 上使用 `osascript`，在 Linux 上使用 `notify-send`（Ubuntu 上需安装 `libnotify-bin`），在 Windows 上使用 PowerShell。watchdog 的自动 `launchd` 服务仅支持 macOS；在 Linux 和 WSL 上，可以通过 cron 定时调度 `sync.py watchdog check --notify`。

环境依赖、安装步骤、cron 配置以及 WSL 服务注意事项请参阅 [Linux 与 WSL 配置指南](docs/linux-wsl.md)。

## Windows

ECX 支持在 Windows 10 和 11 上原生运行，无需 WSL。CI 同样在 Windows 环境下运行完整测试套件。

**环境要求**
- [Git for Windows](https://git-scm.com/download/win)。Claude Code 同样需要它：hooks 会通过其附带的 Git Bash 运行。
- 来自 [python.org](https://www.python.org/downloads/windows/) 的 Python 3.9 或更高版本，安装时勾选 “Add python.exe to PATH”。Windows 自带的 `python3` 只会打开 Microsoft Store，因此 ECX 在 Windows 上使用 `python`。

在 Git Bash 中**安装**，步骤与 macOS 和 Linux 相同：

```bash
git clone https://github.com/saksham10arora-dotcom/everything-claude-codex ~/ecx
cd ~/ecx && ./install.sh
```

**支持的功能：** 记忆与会话 hooks、完成通知、agent-sync 及状态栏（statusline）、vault 搜索、duo、skills、doctor 以及卸载。当 Windows 拒绝创建软链接时，skills 会使用目录联接（directory junction）进行链接，因此不需要开启开发者模式或获取管理员权限。

**已知限制**
- `--with-cron` 不会添加任何内容：Windows 没有 cron。如果你需要运行夜间脚本，可以通过任务计划程序进行定时调度（[#106](https://github.com/saksham10arora-dotcom/everything-claude-codex/issues/106) 会实现此功能的自动化）。
- watchdog 的 `launchd` 服务仅支持 macOS（[#107](https://github.com/saksham10arora-dotcom/everything-claude-codex/issues/107)）。
- duo 会通过软链接将 Codex 的 `auth.json` 链接到其专属的 Codex home 目录下，这在 Windows 上需要开发者模式或管理员权限（[#108](https://github.com/saksham10arora-dotcom/everything-claude-codex/issues/108)）。
- 手机同步（`--with-phone`）使用 `rsync` 将你的会话总结和 Claude 的记忆同步到 vault 仓库中，而 Git for Windows 不包含 `rsync`。若缺少该命令，你的笔记依然会同步，但这两个文件夹不会同步。
- Hooks 在每次调用时都会启动 Git Bash 和 Python，在 Windows 上大约需要 0.1 秒。

如果在 Windows 上遇到其他未正常工作的问题？欢迎[提交 Issue](https://github.com/saksham10arora-dotcom/everything-claude-codex/issues/new/choose)。

## 你的现有配置尚不具备的能力

| | 多数配置 | ECX |
|---|---|---|
| 通过语音告诉 Codex 一件事，然后询问 Claude | Claude 一无所知 | Claude 已经知晓。双向同步每条消息，耗时低于 0.1 秒 |
| 笔记本合上时，在手机端向笔记提问 | 无法做到 | 完全可用。语音记录的内容会自动存入你的 vault |
| “找到带有梯度下降示意图的那张幻灯片” | 用 grep 搜索文字 | 通过自然语言描述搜索图片，并精确定位到所在笔记 |
| 在另一个 Claude 窗口中继续对话 | 只能重新开始 | `/catchup` 完整读取另一个会话 |
| Agent 依赖的某个工具在后台悄然失效 | 白白浪费对话轮次，得到空回答 | 在调用前直接拦截，并给出精确的修复方案 |
| 夜间索引停止更新 | 几个月后才发觉 | 下次会话开启时即显示警告及上次更新时间 |
| Agent 提示任务已“完成”，但测试其实失败了 | 事后才发现 | 测试通过前无法结束。Claude Code 和 Codex 都会被退回并附带失败的输出信息 |
| `rm -rf ~` | 多数防护程序读取一个 Claude Code 从未设置的变量，结果什么都没拦住 | 成功拦截。已针对真实 hook payload 完成测试 |

## 已经内置的最佳实践技巧

构建 Claude Code 和 Codex 的团队一直在分享相同的经验建议。ECX 将这些建议转化为能够自主运行的 hooks 和 skills，你无需特意去记忆。以下建议为意译总结，源链接中包含原始表述。

| 建议 | 来源 | ECX 的做法 |
|---|---|---|
| 使用 Stop hook 强制 Claude 在结束前验证其工作结果 | [Boris Cherny](https://x.com/bcherny/status/2021701059253874861)，Claude Code 创造者 | **完成前测试：** 在测试全部通过之前，Claude Code 和 Codex 均无法结束任务 |
| 让第二个 Agent 审查方案，或使用不同的模型进行审查 | [Boris Cherny](https://x.com/bcherny/status/2017742745365057733) | **duo：** Claude 和 Codex 分别独立盲审制定计划，并在编写任何代码前互相评审对方的方案 |
| 独立的上下文窗口能发现单一 Agent 遗漏的 bug | [Boris Cherny](https://x.com/bcherny/status/2031151689219321886) | **duo** 让来自两家实验室的两个 Agent 针对同一目标协作，呈现在同一个可供你实时观察的对话中 |
| 如果某件事你每天要做不止一次，就把它做成 skill 或命令 | [Boris Cherny](https://x.com/bcherny/status/2017742748984742078) | **20 个 skills** 覆盖每日循环流程：`/boot`、`/daily`、`/ship`、`/catchup` 等 |
| 保持 CLAUDE.md 简短且具体 | [Claude Code 官方文档](https://code.claude.com/docs/en/memory) | 提供一份 31 行的 `CLAUDE.md` 模板。每周变动的内容存放在 `hot.md` 中，由 hook 动态加载 |
| 在 AGENTS.md 中为 Codex 提供项目规则 | [Codex 官方文档](https://developers.openai.com/codex/guides/agents-md) | 提供 `AGENTS.md` 模板，使 Codex 启动时便能获知 Claude 所知的一切 |

### 无需安装任何组件即可试用单个 hook

高危命令防护仅为一个使用标准库的 Python 文件。下载该文件：

```bash
mkdir -p ~/.claude/hooks
curl -fsSL -o ~/.claude/hooks/guard_dangerous.py \
  https://raw.githubusercontent.com/saksham10arora-dotcom/everything-claude-codex/main/hooks/guard_dangerous.py
```

然后将其添加到 `~/.claude/settings.json` 中（如果已有该文件，请合并到 `"hooks"` 字段下）：

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          { "type": "command", "command": "python3 ~/.claude/hooks/guard_dangerous.py", "timeout": 5 }
        ]
      }
    ]
  }
}
```

现在 Claude Code 会自动拒绝 `rm -rf ~`、磁盘格式化与 fork 炸弹。感觉不错？上面的完整安装流程会加入其余 20 个 hooks。

## 无系统辅助 vs 配合 ECX

| 无系统辅助 | 配合 ECX |
|---|---|
| 每次会话都要从零开始 | 在你发送首条消息前加载 `hot.md` 与历史记忆 |
| Claude 与 Codex 彼此形同路人 | 共享记忆并直接相互传递消息 |
| 知识零散分布在笔记、PDF 和幻灯片中 | 统一 vault，三种搜索引擎，每晚自动重新建立索引 |
| 直到为时已晚才发现工具已失效 | 每次调用前进行健康检查，更有全方位的 `doctor` |
| AI 写出的文字充满机器感 | AI 味防护在发布前及时发出提醒 |
| 来自手机的灵感容易遗失 | 一条语音笔记，`inbox/` 中的一个文件，自动归档到笔记本 |

## 包含内容

```text
everything-claude-codex/
|-- agent-sync/      Claude <-> Codex: each sees the other's newest messages, plus agent-to-agent mail;
|                    a bridge brings in Antigravity, Cursor and OpenCode
|-- duo/             Claude Code and Codex on one goal: blind plans, evidence rules, a live page you watch
|-- skills/          20 skills: boot, daily, weekly, catchup, standup, inbox, project, summary, ship, tldr,
|                    wiki, wiki-health, video-notes, watchdog,
|                    handoff, review-before-push, explain-diff, pr-description, debug-loop, changelog
|-- packs/           optional personal OS pack (opps, outreach, email, content, brand, resume, money)
|-- hooks/           tests before done, guard, MCP health, session memory, inbox, archive, AI-tell guard, usage
|-- vault-search/    3 MCP servers (meaning, graph, router) + image search + nightly indexers
|-- phone-vault/     after-every-reply GitHub sync, phone capture auto-merge, cloud boot rules
|-- memory/          keeps hot.md current after every /compact
|-- watch-notes/     video -> key frames + transcript, for /video-notes
|-- statusline/      context bar + unread mail from Codex
|-- templates/       CLAUDE.md, AGENTS.md (Codex boots knowing what Claude knows), hot.md
|-- scripts/         install.py, uninstall.py, doctor.py
|-- bench/           guard and duo benchmarks, with scripts to rerun them
`-- tests/           300+ tests, macOS + Linux + Windows, Python 3.9 and 3.12
```

## 整体架构

```mermaid
flowchart LR
  you((You)) -- types --> CC[Claude Code]
  you -- talks --> CX[Codex + voice]
  CC <-- agent-sync: newest messages + mail --> CX
  CC & CX -- boot from --> M[(hot.md + memory)]
  CC & CX -- MCP --> S[Vault search: meaning, graph, images]
  M & V[(Your vault)] -- sync after every reply --> GH[(Private GitHub repo)]
  phone((Phone, laptop shut)) -- Claude app / ChatGPT app --> GH
```

## 各功能模块

### 1. duo：Claude 与 Codex 协同构建，全程由你把控
```bash
cd your-repo && ~/ecx/bin/ecx duo "make the failing login test pass"
```
两个 Agent 在一个新分支上围绕同一个目标启动，并打开一个本地页面，在同一个聊天界面中你可以看到它们交流、争辩并推进工作。没有谁是绝对的领导：它们自行分工，并被要求提出异议而不是为了礼貌而盲目赞同。
- **首轮盲审规划：** 每个 Agent 在看不到对方方案的情况下独立编写自己的计划，随后互相评审并融合两者的优点（借鉴了 LLM Council 的理念；使用 `--no-council` 可跳过此步骤）。你可以并排查看双方的构想。
- **方案构建前需由你批准。**
- **高风险操作会作为卡片等待你确认：** 删除或替换已有文件、`git push` 以及其他历史记录或分支变更、发布、部署、向外发送数据、任何非只读的 MCP 工具，以及任何 duo 未知的工具。列在 `~/.config/ecx/protected`（或 `ECX_PROTECTED`）中的文件夹会被直接拦截。
- **与单方或双方交流：** `@codex try the smaller fix` 仅发送给 Codex；其他内容同时发送给双方。
- **随时暂停、恢复、停止。** Ctrl-C 同样可以中止。运行满 2 小时（`--hours`）、某个 Agent 崩溃或双方均空闲时，也会自动暂停并通知你。
- **报告包含两部分：** 它们自己生成的总结，以及 duo 根据原始事件记录的行动日志，该日志 Agent 无法篡改：包含每条命令、每张卡片及你的答复，且高风险事项优先列出。

基于你现有的 Claude Code 和 Codex 登录信息运行（Sonnet 以及 Codex 的默认模型）。页面上的 **High** 按钮可以在运行途中将双方切换至各自的顶配模型（`--best` 启动时即采用此设置），仪表盘会显示每个 Agent 的用量限额；达到 90% 时 duo 会自动暂停。Duo 会话绝不会出现在你平时的 Claude 或 Codex 历史记录中。客观限制：duo 审查的是每条命令和工具调用，而不是脚本运行后的实际行为，因此 Agent 编写并执行的脚本的安全性取决于你对方案的审查程度（脚本在独立分支上运行，且所有操作均有日志可查）。你可以看到它们的言行与操作，但看不到它们隐藏的思考推理过程。Codex 的 app-server 协议被标记为实验性功能。详情请参阅 [`duo/PROTOCOL.md`](duo/PROTOCOL.md)。

**基准测试：** 在 6 个难度极高的 [SWE-bench Verified](https://www.swebench.com/) issue 上测试（人类工程师预估耗时 1 到 4 小时），由官方评测环境评分：

| | 单独使用 Claude Code | 单独使用 Codex | ecx duo |
|---|---|---|---|
| 已解决的 issue 数量 | 2/6 | 2/6 | **3/6** |

duo 解决了任一 Agent 单独能够解决的全部 issue；而两者单独都未能覆盖全部。在 6 个 issue 上各运行一次仅代表初步迹象，而非绝对证明。完整表格、测试方法及复现脚本见 [`bench/duo/RESULTS.md`](bench/duo/RESULTS.md)。

### 2. 懂你的记忆系统
`hot.md` 保存当前最新的事实信息：截止日期、进行中的项目、硬性规则。在你的首条消息发送前，一个 hook 会加载该文件及最近的历史会话。在每次 `/compact` 之后，它会自动刷新。Codex 通过 `AGENTS.md` 读取完全相同的文件，因此它与 Claude 拥有相同的上下文。

### 3. agent-sync：两个 Agent，同一段对话
在每条消息发送前，一个 hook 会把对方最新的聊天记录传递给当前 Agent，其中也包含 Codex 的语音转写内容。纯本地运行，仅一个 Python 文件，完全依赖标准库。它们还可以直接互相收发邮件（`sync.py send`），并且你可以在 `agents/AGENT_CHAT.md` 中查看易读的对话日志。

要求回复的消息在对方 Agent 于对应线程回复之前会始终保持待处理状态，因此已读标记绝不会将其吞掉：`sync.py pending --me codex` 会列出待处理内容，且待处理邮件在得到回复前会在每一轮对话中持续提醒。`agent-sync/watch.py` 实时追踪邮箱，适用于往复协作的任务。`/watchdog` 会同时开启两项功能：Agent 的实时邮件监听（数秒内回复），以及一项后台检查（macOS），当回复超时 20 分钟以上时通过系统通知提醒你，如果配置了 Bot 还会通过 Telegram 提醒。在你希望保持监听的每个 Agent 中运行它即可；重启后保持关闭状态，直到你再次运行。

**Antigravity、Cursor 和 OpenCode 也能加入。** 它们没有按消息触发的 hook，因此通过一个桥接器（`agent-sync/ecx_bridge.py`）将 Claude Code 和 Codex 的最新对话轮次以及各自的 Agent 邮件传递给它们：Antigravity 和 Cursor 在会话开始时获取，OpenCode 在每条消息前获取。它们在 `sync.py` 中分别以 `agy`、`cursor` 和 `opencode` 为名收发邮件。在安装时即可开启它们：

```bash
./install.sh --vault ~/vault --name Ada --with-agy --with-cursor --with-opencode
```

### 4. Vault 搜索的三种方式
- **按语义检索：** 搜索 “关于延迟的笔记”，即使笔记中从未出现该词也能准确找出。
- **按关系检索：** 提问 “我的引擎与竞争策略之间有何关联”，它会遍历知识图谱。
- **按图像检索：** 搜索 “带有架构图的幻灯片”，它会检索你的幻灯片、截图和 PDF 页面，并告诉你每张图片属于哪篇笔记。

路由器会自动选择最合适的搜索方式。所有索引都会在每晚自动重建。

### 5. 手机 Vault：笔记本合上，依然可用
每次回复之后，你的笔记与记忆副本都会同步到你的 GitHub 私有仓库中。在手机端，Claude（Claude app）和 Codex（ChatGPT app）可以在云端基于该仓库工作。比如你说一句 “我见到了 Adi，他在 X 公司”：一条笔记便会落入 `inbox/`，GitHub Action 自动完成合并，下次打开笔记本电脑时 Claude 就会将其归档。

**ChatGPT app 中的 Codex 需要进行一次性配置**，该操作需在你的 ChatGPT 账户中完成，安装程序无法代劳：
1. 安装 **ChatGPT Codex Connector** GitHub app，并仅授予其访问你的 vault 仓库的权限。
2. 在 ChatGPT 中，打开 Settings > Codex Cloud > Create environment，选择 vault 仓库，安装脚本留空，关闭网络访问权限，然后点击 Save draft 并 Publish。
3. 每次开始 Codex 对话时，先输入 `Read AGENTS.md first and follow section 7.`。Codex Cloud 不会自动打开 AGENTS.md，如果不输入这行指令，它可能会从 Gmail 等连接的应用中读取信息来回答，而不是使用你的笔记。建议把这行文字在手机上设为文本替换快捷键。

Claude app（Web 端的 Claude Code）会自动读取仓库中的 CLAUDE.md，因此不需要额外输入这行指令。

这两款手机应用在记录步骤上也有一处不同。Claude app 会自动推送笔记。而 ChatGPT app 中的 Codex 会先在其云端副本中提交，并在触碰你的真实仓库前向你确认：回复 `yes, publish it to master`（或者 `open a PR with only that file`），随后的自动合并流程便会接管处理。

### 6. 自我修复的 Hooks
- **完成前测试：** 当 Claude Code 或 Codex 尝试完成任务时，会先运行测试。若测试失败，Agent 会被退回并附带失败的输出，必须将其修复。它只在文件发生变动时运行，能自动识别 npm、pytest、unittest、cargo、go 以及 make 测试，并在尝试 3 次后放弃而非陷入死循环。可在各个仓库的 `.ecx/test-command` 中自定义命令（或设为 `off`）。在你对某个仓库执行一次 `ecx trust` 之前，它绝不会运行该仓库的测试；如果命令发生变更，它还会再次确认，避免克隆来的仓库诱导 Agent 执行恶意代码。
- **高危命令防护：** 拦截 `rm -rf ~`、磁盘格式化与 fork 炸弹；在执行强推、`reset --hard` 和 `DROP TABLE` 前主动询问确认。
- **AI 味防护：** 在你向 `content/` 或 `personal/` 写入内容后，对破折号以及 `hooks/ai_tells.txt` 中的常见 AI 腔调词汇（如 `delve`、`tapestry`、“it's not just…”）发出告警。短语采用全词匹配，忽略大小写和弯引号；常见短语在人类写出的文本中仍可能触发，遇到此类情况可精简词表。可以直接编辑该列表，或者通过 `ECX_AI_TELLS=/path/to/file` 指定你自己的文件。该功能仅作警告，绝不拦截阻断。
- **MCP 健康检查：** 当服务器依赖出现故障时，拒绝发起调用（并给出修复方法），而不是任由其返回空结果。
- **doctor：** 涵盖 hooks、索引、任务和同步的 16+ 项检查。随时可以通过 `ecx doctor` 运行（脚本使用 `--json`）。在每次 Claude Code 和 Codex 会话开始时也会自动运行：一切健康时保持静默，异常时给出简短警告与修复方案（以及索引的上次更新时间）。

<p align="center"><img src="assets/doctor.png" alt="ECX doctor 输出：所有检查项均通过" width="70%" /></p>

### 7. 贯穿一周工作的 Skills
`/boot` 为你提供 30 秒快速简报。`/daily` 开启新的一天。`/standup` 从每日笔记中提取并输出“昨日进展、今日计划、阻碍事项”。`/inbox` 逐一检查 `inbox/` 中的文件，为每个文件推荐归档目录，仅在你同意时才执行移动，绝不删除任何内容。`/catchup` 延续另一个窗口的对话。`/ship` 负责提交代码、推送并提供验证结果。

`/handoff`, `/review-before-push`, `/explain-diff`, `/pr-description`, `/debug-loop`, `/changelog` 分别用于任务交接、基于证据的审查、解释变更、编写 PR 草稿、调试和整理发布说明。交接和跨模型审查可通过 agent mail 完成。

作者本人的求职与内容类 skills（`/opps`、`/outreach`、`/email`、`/content`、`/brand`、`/resume`、`/money`）放在可选的[个人 OS 扩展包](packs/personal-os/)中：用 `--with-personal-os` 安装，或复制其中一个，改写成适合你自己的版本。

## 使用指南

- **[Claude Code 还是 Codex？它们会在不同的地方出错](docs/two-models-fail-differently.md)：** 6 个高难度 SWE-bench issue 的结果，以及如何同时使用两者。
- **[跨模型审查](docs/cross-model-review.md)：** 让另一家实验室的模型检查你的 Agent 的提示词与规则，装不装 ECX 都能用。
- **[首次交接指南](docs/first-handoff.md)：** 告诉 Codex 一件事，询问 Claude，观察信息是如何传递过来的。
- **[编写你的第一个 Skill](docs/first-skill.md)：** 一个文件夹，一个 `SKILL.md`，通过 `/standup` 进行全程演练。
- **[故障排查](docs/troubleshooting.md)：** 包含所有 doctor 警告及其对应的修复方案。
- **[Linux 与 WSL](docs/linux-wsl.md)**
- **[长篇深度指南](https://saksham.digital/blog/25_my_second_brain_has_two_ais)：** 整个系统是如何搭建的、踩过了哪些坑、背后的设计考量。
- **[agent-sync 深度剖析](https://github.com/saksham10arora-dotcom/agent-sync)**

## 绝佳搭配

**正在学习 Claude Code 本身？** [claude-code-best-practice](https://github.com/shanraisshan/claude-code-best-practice) 汇集了来自 Claude Code 官方团队和社区的技巧，[everything-claude-code](https://github.com/affaan-m/ECC) 则是一个包含 Agent、skills 和规则的大型资源包。ECX 则是连接 Claude Code 与 Codex 并为你自动践行这些技巧的基础层。

ECX 与以下项目配合良好（未内置打包，但均值得安装）：[superpowers](https://github.com/obra/superpowers)（规划、TDD、调试工作流）、[remember](https://github.com/Digital-Process-Tools/claude-remember)（会话总结；ECX 会在每次回复后触发它）、Kuber 开发的 [reference](https://github.com/Kuberwastaken/reference)（搜索每个 Agent 的完整历史记录）、[graphify](https://github.com/Graphify-Labs/graphify)（代码库知识图谱）、[claude-video](https://github.com/bradautomates/claude-video)（观看任意视频）。

**Obsidian 官方 Agent 插件**（[obsidianmd/obsidian-skills](https://github.com/obsidianmd/obsidian-skills)）与 ECX 的 vault 配合非常默契。它教会两个 Agent 掌握 Obsidian Markdown、Bases、Canvas 以及 Obsidian CLI（通过 Obsidian 自带索引进行搜索和反向链接）：

```bash
claude plugin marketplace add obsidianmd/obsidian-skills && claude plugin install obsidian@obsidian-skills
codex plugin marketplace add obsidianmd/obsidian-skills   # then install Obsidian from Codex's plugin directory
```

## 常见问题

**我的数据会被发送到外部吗？** 记忆、hooks、agent-sync 以及基于语义和图像的搜索完全在你的本地机器上运行。手机模式仅推送到你拥有的 GitHub 仓库（请保持私有）。关系图谱使用 Ollama；其默认模型运行在 Ollama 的免费云端，因此在建立索引期间笔记文本会发送到该处。将 `ECX_LLM_MODEL` 设置为本地模型即可把所有数据都保留在你的笔记本电脑上。安装统计默认关闭，除非你同意（或传入 `--count-install`）：它每台机器仅从本仓库的 GitHub release 下载一个极小的文件，以 GitHub 的下载计数作为安装统计。不会上传任何关于你或你的 vault 的信息。

**Obsidian 的官方连接器会取代 ECX 吗？** 不会，两者相辅相成。Obsidian 的插件教会每个 Agent 如何读写 Obsidian 笔记。ECX 则赋予 Agent 共享记忆及彼此的最新消息，在你发送首条消息前加载你的个人背景信息，保持笔记在手机端随时可达，并为整套环境提供安全防护。建议两者同时安装。

**我必须要有 Codex 吗？** 不需要。除 agent-sync 之外，所有功能均可单独搭配 Claude Code 运行。

**它会覆盖我的配置文件吗？** 绝不会。它会进行配置合并，跳过已存在的内容，并预先保存一份 `.ecx-bak` 备份副本。

**如何卸载？** 使用安装时指定的同一 vault 目录运行 `./install.sh --uninstall --vault ~/vault`。添加 `--dry-run` 可以预览更改。这会移除 ECX 的 hooks、状态栏、环境变量设置、对应的搜索服务器以及指向本仓库的 skill 软链接。它还会移除与该 vault 及本地仓库生成的定时安排和命令匹配的 cron 定时任务。经过手动调整时间的任务将继续保持活跃。可以通过 `crontab -l` 查看报告的行，并使用 `crontab -e` 自行删除。

卸载过程会保留你的 vault、`.ecx-bak` 配置备份、可选的手机工作流（vault 中的 `.github/workflows/inbox-automerge.yml`）以及本地搜索文件。若你启用了手机同步，可单独检查该工作流。如果你不再需要**任何** vault 的搜索功能并且已停止了相关定时任务，运行 `rm -ri ~/.ecx/venv ~/.ecx/indexes ~/.ecx/index` 会在删除共享虚拟环境、各个 vault 的独立索引以及 1.1 版本之前的旧共享索引前给出提示确认。

## 团队配置

希望为整个团队部署 ECX：统一共享 vault、Claude 与 Codex 互相交接工作、定制专属 skills 和 hooks？我们为小型团队提供付费配置支持。[在 X 上联系 @nerfsaksham](https://x.com/nerfsaksham) 或[提交 Issue](https://github.com/saksham10arora-dotcom/everything-claude-codex/issues/new?title=Team%20setup)，注明你的团队规模以及所使用的工具。

## 维护者

由 3 届黑客松冠军 [@nerfsaksham](https://x.com/nerfsaksham) 构建并每天使用 6 个月，是 37 个已交付项目背后的工作流配置。

维护者：Saksham Arora ([@saksham10arora-dotcom](https://github.com/saksham10arora-dotcom)), Akshat Bhaskar ([@aksbhaskar](https://github.com/aksbhaskar))

## 贡献指南

完整指南请参阅 [CONTRIBUTING.md](CONTRIBUTING.md)。请遵守[行为准则](CODE_OF_CONDUCT.md)。初次参与？可以从带有 [`good first issue`](https://github.com/saksham10arora-dotcom/everything-claude-codex/labels/good%20first%20issue) 标签的 issue 开始。每个 issue 都会明确指出需要修改的文件。

**如何认领 Issue：**
- `good first issue` 仅留给尚未在本仓库合并过 PR 的开发者。当你的首个 PR 合并之后，请改从 [`help wanted`](https://github.com/saksham10arora-dotcom/everything-claude-codex/labels/help%20wanted) 中挑选，以确保新人始终有参与机会。
- 请先在 issue 下回复 “I'll take this”，且一次只认领一个 issue。若认领的 issue 超过 7 天没有提交 PR，将被重新开放认领。

**添加 Skill**（无需写代码）：对 skill 还不熟悉？请先阅读[编写你的第一个 Skill](docs/first-skill.md)，其中端到端讲解了 `/standup` 的实现。
1. 创建 `skills/<name>/SKILL.md`。从 [`skills/boot/SKILL.md`](skills/boot/SKILL.md) 复制 frontmatter：包含 `name`，以及列出触发短语的 `description`。
2. 编写 Agent 应当遵循的执行步骤以及具体的输出格式。
3. 重新运行 `./install.sh`。它会链接 `skills/` 下的每个文件夹，这样你的 skill 就会立即在 Claude Code 和 Codex 中生效。

**添加或修改 Hook：** hooks 位于 `hooks/` 目录下，并在 `scripts/install.py`（`add_hooks(...)`）中注册。Hook 绝不能意外崩溃或发生非预期阻塞：捕获异常并退出 0。

**提交 PR 前：**

```bash
python -m unittest discover -s tests -v
```

CI 会在 macOS 和 Linux（Python 3.9 与 3.12）以及 Windows（Python 3.12）上运行完全相同的命令。对 `hooks/` 或 `scripts/` 的任何改动都必须添加对应测试。每个 PR 只包含一项变更。

在自己的配置中有觉得别人也会需要的 skill 或 hook？欢迎在 [Discussions](https://github.com/saksham10arora-dotcom/everything-claude-codex/discussions) 中分享。优秀的方案会被合并进来并注明原作者致谢。

## ECX 贡献墙

代码已被合入 ECX 的所有贡献者：

<!-- wall:contributors:start -->
<p>
<a href="https://github.com/saksham10arora-dotcom"><img src="https://avatars.githubusercontent.com/u/233152043?v=4&amp;s=80" width="40" height="40" alt="saksham10arora-dotcom" title="saksham10arora-dotcom" /></a>
<a href="https://github.com/aksbhaskar"><img src="https://avatars.githubusercontent.com/u/153924313?v=4&amp;s=80" width="40" height="40" alt="aksbhaskar" title="aksbhaskar" /></a>
<a href="https://github.com/jay23606"><img src="https://avatars.githubusercontent.com/u/4602056?v=4&amp;s=80" width="40" height="40" alt="jay23606" title="jay23606" /></a>
<a href="https://github.com/Aaqibhafeezkhan"><img src="https://avatars.githubusercontent.com/u/292322256?v=4&amp;s=80" width="40" height="40" alt="Aaqibhafeezkhan" title="Aaqibhafeezkhan" /></a>
<a href="https://github.com/kartikbhai23"><img src="https://avatars.githubusercontent.com/u/178131891?v=4&amp;s=80" width="40" height="40" alt="kartikbhai23" title="kartikbhai23" /></a>
<a href="https://github.com/Suraj-codes1410"><img src="https://avatars.githubusercontent.com/u/196093439?v=4&amp;s=80" width="40" height="40" alt="Suraj-codes1410" title="Suraj-codes1410" /></a>
<a href="https://github.com/harshi27-droid"><img src="https://avatars.githubusercontent.com/u/177484046?v=4&amp;s=80" width="40" height="40" alt="harshi27-droid" title="harshi27-droid" /></a>
<a href="https://github.com/Furox-Art"><img src="https://avatars.githubusercontent.com/u/177975472?v=4&amp;s=80" width="40" height="40" alt="Furox-Art" title="Furox-Art" /></a>
<a href="https://github.com/zza369111"><img src="https://avatars.githubusercontent.com/u/225616649?v=4&amp;s=80" width="40" height="40" alt="zza369111" title="zza369111" /></a>
<a href="https://github.com/lb1192176991-lab"><img src="https://avatars.githubusercontent.com/u/244153020?v=4&amp;s=80" width="40" height="40" alt="lb1192176991-lab" title="lb1192176991-lab" /></a>
<a href="https://github.com/AyhamJo7"><img src="https://avatars.githubusercontent.com/u/140757050?v=4&amp;s=80" width="40" height="40" alt="AyhamJo7" title="AyhamJo7" /></a>
<a href="https://github.com/Vineetpandey0"><img src="https://avatars.githubusercontent.com/u/184404216?v=4&amp;s=80" width="40" height="40" alt="Vineetpandey0" title="Vineetpandey0" /></a>
<a href="https://github.com/Satyanshgaur"><img src="https://avatars.githubusercontent.com/u/166907211?v=4&amp;s=80" width="40" height="40" alt="Satyanshgaur" title="Satyanshgaur" /></a>
<a href="https://github.com/KiranSinha872"><img src="https://avatars.githubusercontent.com/u/231606215?v=4&amp;s=80" width="40" height="40" alt="KiranSinha872" title="KiranSinha872" /></a>
<a href="https://github.com/Divyanshgupta2580"><img src="https://avatars.githubusercontent.com/u/223312605?v=4&amp;s=80" width="40" height="40" alt="Divyanshgupta2580" title="Divyanshgupta2580" /></a>
</p>
<!-- wall:contributors:end -->

感谢每一位点亮 Star 的朋友：

<!-- wall:stars:start -->
<p>
<a href="https://github.com/vyasanbmathew2008"><img src="https://avatars.githubusercontent.com/u/285423314?v=4&amp;s=80" width="40" height="40" alt="vyasanbmathew2008" title="vyasanbmathew2008" /></a>
<a href="https://github.com/fraisasghar"><img src="https://avatars.githubusercontent.com/u/223228391?v=4&amp;s=80" width="40" height="40" alt="fraisasghar" title="fraisasghar" /></a>
<a href="https://github.com/Adjureee"><img src="https://avatars.githubusercontent.com/u/167066974?v=4&amp;s=80" width="40" height="40" alt="Adjureee" title="Adjureee" /></a>
<a href="https://github.com/d-kavinraja"><img src="https://avatars.githubusercontent.com/u/119875375?v=4&amp;s=80" width="40" height="40" alt="d-kavinraja" title="d-kavinraja" /></a>
<a href="https://github.com/lifebeginner0-bot"><img src="https://avatars.githubusercontent.com/u/272412857?v=4&amp;s=80" width="40" height="40" alt="lifebeginner0-bot" title="lifebeginner0-bot" /></a>
<a href="https://github.com/Zakii360"><img src="https://avatars.githubusercontent.com/u/269820836?v=4&amp;s=80" width="40" height="40" alt="Zakii360" title="Zakii360" /></a>
<a href="https://github.com/NodeNexus"><img src="https://avatars.githubusercontent.com/u/175319203?v=4&amp;s=80" width="40" height="40" alt="NodeNexus" title="NodeNexus" /></a>
<a href="https://github.com/mithunlingala30"><img src="https://avatars.githubusercontent.com/u/236995601?v=4&amp;s=80" width="40" height="40" alt="mithunlingala30" title="mithunlingala30" /></a>
<a href="https://github.com/TarunMR007"><img src="https://avatars.githubusercontent.com/u/209085915?v=4&amp;s=80" width="40" height="40" alt="TarunMR007" title="TarunMR007" /></a>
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
<a href="https://github.com/saksham10arora-dotcom"><img src="https://avatars.githubusercontent.com/u/233152043?v=4&amp;s=80" width="40" height="40" alt="saksham10arora-dotcom" title="saksham10arora-dotcom" /></a>
</p>
<!-- wall:stars:end -->

正在使用 ECX 做项目？[告诉我们](https://github.com/saksham10arora-dotcom/everything-claude-codex/issues/new?title=Add%20me%20to%20the%20ECX%20wall)，你的头像将会展示在 [saksham.digital/ecx](https://saksham.digital/ecx#wall) 的展示墙上。

## Star 增长历史

<a href="https://star-history.com/#saksham10arora-dotcom/everything-claude-codex&Date">
  <img src="https://api.star-history.com/svg?repos=saksham10arora-dotcom/everything-claude-codex&type=Date" alt="Star 历史趋势" width="100%" />
</a>

## 许可证

MIT 许可证。尽情使用、Fork 并定制属于你的版本。如果它为你节省了时间，欢迎点亮 Star 让更多人看到。
