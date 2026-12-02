[![SuperARIS — Your personal research agent with ARIS (Auto Research In Sleep), powered by a team of agents.](assets/superaris-banner.png)](https://wanshuiyin.github.io/SuperARIS/)

**SuperARIS — Your personal research agent with ARIS (Auto Research In Sleep, ~20k stars), powered by a team of agents.**

**你的个人科研 Agent，基于 ARIS，由一支常驻 Agent 团队协作推进。**

[![Homepage](https://img.shields.io/badge/Homepage-Live%20demo-0969da?style=flat)](https://wanshuiyin.github.io/SuperARIS/) [![Quick Start](https://img.shields.io/badge/Quick%20Start-Herdr%20%2B%20Orca-2da44e?style=flat)](#快速开始) [![使用文档](https://img.shields.io/badge/Guides-Docs-0d9488?style=flat)](#使用文档) [![Preview v0.1.0](https://img.shields.io/badge/Preview-v0.1.0-6e7781?style=flat)](pyproject.toml) [![English](https://img.shields.io/badge/Language-English-8250df?style=flat)](README.md)<br>[![Built on ARIS](https://img.shields.io/badge/Built%20on-ARIS-455299?style=flat)](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep) [![Cite ARIS](https://img.shields.io/badge/Cite%20ARIS-BibTeX-556b52?style=flat)](#cite-aris) [![MIT License](https://img.shields.io/badge/License-MIT-555555?style=flat)](LICENSE) [![加入共享社区](https://img.shields.io/badge/Join%20Community-ARIS-07a65a?style=flat)](#community)

[![看看团队怎样推进研究 — 中文动图预览](assets/demo-zh.gif)](https://wanshuiyin.github.io/SuperARIS/media/demo-zh.mp4)

**[▶ 播放完整 1080p 中文演示 · 约21秒](https://wanshuiyin.github.io/SuperARIS/media/demo-zh.mp4)**

*动图预览，点击播放高清完整版。示例项目与数据。*

**Orca 多模型团队：**[主页交互版](https://wanshuiyin.github.io/SuperARIS/?host=orca&lang=zh#workbench) · [中文视频](https://wanshuiyin.github.io/SuperARIS/media/orca-multi-demo-zh.mp4) · [English video](https://wanshuiyin.github.io/SuperARIS/media/orca-multi-demo-en.mp4)。保留[单模型团队（3 个 Codex Agent）](https://wanshuiyin.github.io/SuperARIS/orca-demo/?team=codex&lang=zh)及其[中文](https://wanshuiyin.github.io/SuperARIS/media/orca-demo-zh.mp4)/[英文](https://wanshuiyin.github.io/SuperARIS/media/orca-demo-en.mp4)原视频。

<a id="快速开始"></a>

## 1. 🚀 快速开始

准备好 Python 3.10+、Git 和 [pipx](https://pipx.pypa.io/stable/installation/)，以及已配置模型访问的所选 Agent CLI（`codex`、`claude`、`agy`）。安装一次，再打开向导：

```bash
pipx install "git+https://github.com/wanshuiyin/SuperARIS.git"
superaris
```

依次选择语言、项目、工作台、团队和模型；已安装的 Herdr、Orca 或 Rex 会直接复用。

已安装后，用 `superaris update --check` 检查、`superaris update` 更新。
[旧版首次引导与原项目 receiver 刷新 →](docs/DEPENDENCIES.md#updates)

也可以进入新项目目录，明确选择一种工作台启动：

| 工作台 | 在当前项目启动 | 安装与使用指南 |
|---|---|---|
| **Herdr（默认）** | `superaris start . --host herdr` | [工作台与启动](docs/WORKBENCH.md) · [Windows](docs/WINDOWS.md) |
| **Orca（可选）** | `superaris start . --host orca` | [Orca 安装与使用](docs/ORCA.md) |
| **Rex（可选）** | `superaris start . --host rex` | [Rex 安装与使用](docs/REX.md) |

研究数学问题时，输入 `mathrsi` 即可在同一工作台使用 MathRSI 的数学工作流，并按需选择领域插件。[MathRSI 工作台指南 →](docs/MATHRSI.md)

使用 Orca 前，先安装并打开[官方应用](https://www.onorca.dev/)；若 CLI 不可用，在 **Settings → General → Orca CLI** 注册命令。已有项目重入时保留原工作台与团队。[更多安装方式 ↓](#安装与启动)

<a id="近期更新"></a>

## 2. 📢 近期更新

- **2026-11-25** — ![NEW](https://img.shields.io/badge/NEW-red?style=flat-square) macOS 用户可用 `superaris start . --host rex` 在 Rex 原生终端窗格中启动团队，回到同一项目即可接续。[使用指南](docs/REX.md) · [#12](https://github.com/wanshuiyin/SuperARIS/pull/12)

- **2026-11-16** — ![NEW](https://img.shields.io/badge/NEW-red?style=flat-square) 📊 **看清团队协作与交付**：浏览器看板、自动刷新的终端总览与 Herdr 独立协作进度标签页，展示谁在等谁、最近交付和下一步；首页新增双标签交互示例，可打开完整浏览器视图（[#9](https://github.com/wanshuiyin/SuperARIS/pull/9)、[指南](docs/BOARD.md)、[交互示例](https://wanshuiyin.github.io/SuperARIS/?case=progress&lang=zh#workbench)）。
- **2026-11-16** — ![NEW](https://img.shields.io/badge/NEW-red?style=flat-square) 🧩 AGY 新增 Orchestrator Carbon／Argon 与 Hydrogen XHigh 可选项；用短阶段计划、证据回交和成员间有界提问澄清衔接研究工作，沿用原任务记录与 MCP 协作（[#9](https://github.com/wanshuiyin/SuperARIS/pull/9)）。
- **2026-11-14** — ![FIX](https://img.shields.io/badge/FIX-2ea44f?style=flat-square) 🛟 Herdr 中原主控无法核实时，通知收件已暂停；启动失败显示具体错误与日志路径（[#8](https://github.com/wanshuiyin/SuperARIS/pull/8)）。
- **2026-11-14** — ![NEW](https://img.shields.io/badge/NEW-red?style=flat-square) 🔄 新增终端自更新：用 `superaris update --check` 检查、`superaris update` 升级，按真实 Git commit 核验同版本新提交，保留项目记录与 Agent 会话；收件按原项目命令刷新（[#7](https://github.com/wanshuiyin/SuperARIS/pull/7)、[指南](docs/DEPENDENCIES.md#updates)）。
- **2026-11-13** — ![NEW](https://img.shields.io/badge/NEW-red?style=flat-square) 🧠 **释放 Gemini 的研究潜力**：将写作角色拓展为“研究与写作”，让 Gemini 从研究构思、方法讨论到论文主写全程参与，并新增 Carbon／Hydrogen 模型选项。Herdr 中显式启用自动化的 AGY 常驻会话可收到报告后自动接续；原有 ARIS workflow、skills 与 MCP 协作保持可用（[#5](https://github.com/wanshuiyin/SuperARIS/pull/5)、[#6](https://github.com/wanshuiyin/SuperARIS/pull/6)）。
- **2026-11-13** — ![FIX](https://img.shields.io/badge/FIX-2ea44f?style=flat-square) 🛠️ 修复部分团队恢复：使用 `--only-role` 选择成员时，保留已记录的自定义角色、客户端与模型，包括中断后的启动恢复（[#4](https://github.com/wanshuiyin/SuperARIS/pull/4)）。
- **2026-11-11** — ![FIX](https://img.shields.io/badge/FIX-2ea44f?style=flat-square) 🔧 完善 SSH 实验派工、里程碑验收和排障收口；默认 ARIS 版本已纳入代码／配置同步与已有环境复用修复（[#3](https://github.com/wanshuiyin/SuperARIS/pull/3)、[ARIS #497](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/pull/497)）。
- **2026-11-09** — ![NEW](https://img.shields.io/badge/NEW-red?style=flat-square) 🤝 自定义各角色的客户端与模型，支持 AGY 主控及无 Codex 团队（[#2](https://github.com/wanshuiyin/SuperARIS/pull/2)）。
- **2026-11-09** — ![NEW](https://img.shields.io/badge/NEW-red?style=flat-square) 📊 用 `superaris usage` 按角色与客户端查看本地用量（[#1](https://github.com/wanshuiyin/SuperARIS/pull/1)、[指南](docs/USAGE.md)）。
- **2026-11-09** — ![NEW](https://img.shields.io/badge/NEW-red?style=flat-square) 🪟 可选 Orca 工作台，切换多模型／三 Codex 团队演示（[安装](docs/ORCA.md)、[交互演示](https://wanshuiyin.github.io/SuperARIS/?host=orca&lang=zh#workbench)）。

<a id="项目简介"></a>

## 3. ✨ 项目简介

和你的个人 Agent 讨论科研目标，让它组织团队、分配工作、核验成果，并跟进下一步。想深入讨论一个想法、共同修改一段正文，或亲自接手时，直接进入相应成员的会话。

SuperARIS 基于 [ARIS](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep)（Auto Research In Sleep，约 2 万 GitHub stars），为每个角色提供所需的科研流程与项目上下文。团队围绕同一个项目持续协作，分工清楚，研究记录随项目保存，明天回来还能接着做。

<a id="一个个人-agent一支持续协作的团队"></a>

## 4. 🤝 一个个人 Agent，一支持续协作的团队

主 Agent 把握研究方向、组织分工并回收成果。Codex 可以实现实验与核查证据，Gemini 可以共同讨论立意、组织论证并主写论文正文。主 Agent 也可以在授权范围内直接执行任务或编码。每个成员都有自己的常驻会话，你可以直接与它共创，让讨论接着已有上下文继续。

Codex 交回实验后，你可以直接问主控“为什么基线落后？”，和它一起看证据。接着说“用相同预算再比一次”，主控就应把修改交回原来的 Codex 会话，并验收新结果。

新团队统一有主 Agent、工程与**研究与写作**（内部 `writer`）三个角色：推荐预设有全部 Codex、Claude Code 主控/研究写作配 Codex 工程，或 Claude Code / Codex / Antigravity。也可以在向导选择**自定义团队**，让三个角色各选 Codex、Claude Code、Antigravity 或 [Pi（Herdr / Rex）](docs/WORKBENCH.md#pi)，包括 AGY 主控以及没有 Codex 的组合。每个角色有独立的模型选择与会话；任意 AGY 角色均可在向导选择 Gemini 4 Argon High、Carbon High、Hydrogen High 或手填型号，默认仍沿用原生 CLI 设置。临时 MCP worker 和需要全新上下文的独立 reviewer 继续在后台协作。

研究与写作角色可以定义问题、提出候选方法与推导草案、建议能区分假设的实验，并主写论文。例如主控并行派发方法讨论和基线实验，核验返回证据后调整后续派工，再组织基于结果的写作与 fresh MCP 审阅。待验证的想法、决定和交付沿原项目记录保存；这份职责可由任意已配置客户端或模型承担。

<a id="每个成员都能使用-aris"></a>

## 5. 🧩 每个成员都能使用 ARIS

各角色拿到自己的任务、工作范围、ARIS 导航和所需技能，在执行时读取相应流程。你可以让主 Agent 推进完整科研 pipeline，把一段 workflow 委派给协作者，也可以只调用一个 skill 处理眼前的问题。

| 你想做什么 | ARIS 入口 |
|---|---|
| 从研究方向推进到论文 | [research-pipeline](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/main/skills/research-pipeline/SKILL.md) |
| 寻找、筛选并验证研究想法 | [idea-discovery](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/main/skills/idea-discovery/SKILL.md) |
| 实现实验计划并收集结果 | [experiment-bridge](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/main/skills/experiment-bridge/SKILL.md) |
| 迭代审阅、修订和复核 | [auto-review-loop](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/main/skills/auto-review-loop/SKILL.md) |
| 将核验过的成果写成论文 | [paper-writing](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/main/skills/paper-writing/SKILL.md) |

这些流程使用你已配置的工具，并保留 ARIS 原有的审阅和验收要求。[技能与项目上下文 →](docs/PROJECT_CONTEXT.md)

<a id="主动跟进工作"></a>

## 6. ⚡ 主动跟进工作

项目运行期间，SuperARIS 跟踪已登记的任务、结果文件和交付报告。原主会话仍在运行时，关闭工作台窗口也不打断跟进。主 Agent 根据这些更新收回完成的工作、核对证据，再推进下一项已授权步骤。

人工掌控的会话通过通知收件；显式交给自动化的 Codex 和 Herdr / Rex AGY 会话，在空闲且已验证输入框为空时可自动接续。CC 与 Orca AGY 仍通过通知收件。[收件与工作接续 →](docs/RESULTS_AND_MEMORY.md)

[![SuperARIS 主动协作机制：常驻团队与 MCP 交付，经 receiver 通知原主 Agent 验收与推进，并记录项目进度以供恢复。](assets/proactive-mechanism-zh.png)](assets/proactive-mechanism-zh.png)

*主动协作、验收与项目记录的接续机制。点击查看原图。*

<a id="长期项目记忆"></a>

## 7. 🧠 长期项目记忆

选择项目目录后，SuperARIS 可以在下次打开时找回这个项目的团队、会话和待收结果。普通目录就能用；多人同时改代码时，可以用独立写入目录或 Git worktree 分工。

目标、决定、纠正、结果和下一步，保存在项目原有的笔记与 research wiki 中。Agent 随工作更新这些记录，恢复时重新读回。研究上下文跨天、跨会话留在项目里，你也可以直接查看和修改这些文件。

原团队仍在运行时，重新打开即可继续对话；换一个新会话，也能从项目恢复入口接上已有工作。[上下文与恢复 →](docs/PROJECT_CONTEXT.md)

[![SuperARIS 项目记忆：今天的团队随工作更新项目文件，后续会话读回这些记录并核对当前任务与实际产物。](assets/project-memory-zh.png)](assets/project-memory-zh.png)

*项目文件承接跨天、跨会话的研究进度。点击查看原图。*

<a id="安装与启动"></a>

## 8. 📦 安装与启动

需要 Python 3.10+、macOS / Linux / Windows、[Herdr](https://herdr.dev)（默认）、[可选的 Orca Terminal v1 工作台](docs/ORCA.md)或[可选的 Rex 工作台](docs/REX.md)，以及配置好模型访问的所选原生 CLI（`codex`、`claude`、`agy`）。

```bash
pipx install 'git+https://github.com/wanshuiyin/SuperARIS.git'
superaris
```

选择界面语言、项目、团队和模型，确认后进入工作台。可以直接给主 Agent 一个任务，也可以先打开团队，再讨论要做什么。界面语言与论文、任务语言分别选择。

| 推荐预设 | 主 Agent | 工程 | 研究与写作 |
|---|---|---|---|
| Codex | Codex | Codex | Codex |
| Claude Code + Codex | Claude Code | Codex | Claude Code |
| Claude Code + Codex + Antigravity | Claude Code | Codex | Antigravity |

预设只是快捷选项，不限制角色客户端。例如在**自定义团队**中选择 AGY 主控、CC 工程、AGY 研究与写作，也可运行：

```bash
superaris start /path/to/project --role main=agy --role engineer=claude --role writer=agy
```

新 Orca 或 Rex 项目加 `--host orca` 或 `--host rex`，各角色请求模型用 `--model ROLE=MODEL`。两个 AGY 角色是独立会话。CC 与 Orca AGY 后续收件仍通过可见通知；Herdr 与 Rex 中显式交给自动化的 AGY 可在已验证的空闲空输入框接续，Codex 自动化会话保留原有输入保护。

新工作台采用相同的三窗格布局；已有团队和待完成启动保持原选择，`--only-role` 可明确选择子集。

SuperARIS 在需要时获取固定版本的 ARIS 资源；已有 ARIS 源码和定制技能可按文档选择来源。[依赖与更新 →](docs/DEPENDENCIES.md)

<details>
<summary>其它安装方式与已有 ARIS 源码</summary>

安装本地 wheel（也适用于离线安装）：

```bash
python3 -m pip install --no-index --no-deps /path/to/superaris-0.1.0-py3-none-any.whl
python3 -m superaris
```

在独立环境中从源码安装：

```bash
git clone https://github.com/wanshuiyin/SuperARIS.git
cd SuperARIS
python3 -m venv .venv
.venv/bin/python -m pip install .
.venv/bin/superaris
```

明确选择已有 ARIS 源码：

```bash
SUPERARIS_ARIS_REPO=/path/to/aris superaris
```

帮助、计划预览和向导取消不会获取 ARIS。固定版本、本地缓存与已有 receiver 的兼容说明见[依赖与来源](docs/DEPENDENCIES.md)。

</details>

<a id="windows"></a>

## 9. 🪟 Windows

原生 Windows Terminal / PowerShell 路径需要 Python 3.10+ 与 Git：

```powershell
py -m pip install --user pipx
py -m pipx ensurepath
# ensurepath 后重新打开终端。
pipx install "git+https://github.com/wanshuiyin/SuperARIS.git"
superaris
```

确认启动后，可通过官方 Windows 安装器补装缺失的 Herdr。原生 CLI 的登录与信任由你交互完成；本地 wheel 安装无需 Git。[Windows 安装、恢复与支持范围 →](docs/WINDOWS.md)

<a id="使用文档"></a>

## 10. 📚 使用文档

- [可选本地用量检测](docs/USAGE.md)：`superaris usage PROJECT --by-role --json`

- [Windows 安装与支持范围](docs/WINDOWS.md)
- [工作台、角色与人工接手](docs/WORKBENCH.md)
- [只读协作进度视图](docs/BOARD.md)：`superaris board 项目目录 --open`
- [技能、上下文与恢复](docs/PROJECT_CONTEXT.md)
- [主动跟进与项目记忆](docs/RESULTS_AND_MEMORY.md)
- [ARIS 来源、依赖与更新](docs/DEPENDENCIES.md)
- [参与贡献与本地开发](CONTRIBUTING_CN.md)

<a id="参与贡献"></a>

## 11. 🛠️ 参与贡献

欢迎反馈问题、完善文档与翻译、贡献代码。参见[贡献指南](CONTRIBUTING_CN.md)，了解本地开发、针对性验证与 PR 流程。

<a id="community"></a>

<a id="社区"></a>

## 12. 💬 社区

SuperARIS 与 [ARIS 科研社区](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/main/README_CN.md#community)共用同一个微信交流群，交流 Agent 协作与 AI 科研工作流。下方二维码直接引用 ARIS 上游维护的原图。

<img src="https://raw.githubusercontent.com/wanshuiyin/Auto-claude-code-research-in-sleep/main/docs/wechat_group.jpg" alt="ARIS 共享科研交流群微信二维码" width="300">

<a id="cite-aris"></a>

## 13. 📖 Cite ARIS

SuperARIS 基于 ARIS 的科研流程、审阅机制与项目知识积累。如果这些能力帮助了你的研究，请引用 [ARIS 技术报告](https://arxiv.org/abs/2605.03042)：

```bibtex
@article{yang2026aris,
  title={ARIS: Autonomous Research via Adversarial Multi-Agent Collaboration},
  author={Yang, Ruofeng and Li, Yongcan and Li, Shuai},
  journal={arXiv preprint arXiv:2605.03042},
  year={2026}
}
```

感谢 [ARIS](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep) 提供科研底座，[Herdr](https://herdr.dev) 提供常驻原生会话。SuperARIS 使用 [MIT 许可](LICENSE)，源码归属见 [NOTICE](NOTICE)。
