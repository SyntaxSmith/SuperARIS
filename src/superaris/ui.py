"""Small Simplified Chinese/English vocabulary for the SuperARIS interface."""

language = "zh"

_EN = {
    "原 Rex 会话已关闭。用 --rebuild-missing 按原配置重建，所有角色将等待新分工。":
        "The original Rex sessions are gone. Use --rebuild-missing to rebuild the saved team and wait for fresh assignments.",
    "原 Rex 会话已关闭。按原配置重建工作台，并让所有角色等待新分工？[y/N]":
        "The original Rex sessions are gone. Rebuild the saved team and wait for fresh assignments? [y/N]",
    "原工作台记录已归档至 {archive}": "Archived the previous workbench records in {archive}",
    "数学主研": "Research lead",
    "构造与计算": "Construction & computation",
    "证明与推导": "Proof & derivation",
    "研究模式": "Research mode",
    "ARIS：通用科研": "ARIS: general research",
    "MathRSI：数学研究": "MathRSI: mathematical research",
    "MathRSI 仓库目录（或设置 MATHRSI_REPO）": "MathRSI checkout directory (or set MATHRSI_REPO)",
    "数学领域插件（可留空，填写 plugins 下目录名）": "Mathematical domain plugin (optional directory name under plugins)",
    "工作台：{brand} · {name}": "Workbench: {brand} · {name}",
    "研究模式：{profile}": "Research mode: {profile}",

    "手动输入模型 ID 或原生名称": "Enter a model ID or native display name",
    "Orchestrator 在同一会话内协调规划与执行，不增加团队角色。": "Orchestrator coordinates planning and execution within one session; it adds no team role.",
    '未知': 'unknown',
    '本地用量 / Usage': 'Local usage',
    '范围内本地观测；缺失字段为未知。': 'Local observations in range; missing fields are unknown.',
    '{label}：请求 {requests}，输入 {input}，缓存读 {read}，缓存写 {write}，输出 {output}，等效 {equivalent}，占比 {share}；状态 {status}': '{label}: requests {requests}, input {input}, cache read {read}, cache write {write}, output {output}, equivalent {equivalent}, share {share}; status {status}',
    "：": ": ",
    "主会话：统筹、恢复与验收": "Main: coordination, recovery and acceptance",
    "工程：实现与事实核查": "Engineering: implementation and fact checking",
    "研究与写作：方法、论证与正文": "Research & Writing: methods, argument and prose",
    "主会话": "Main", "工程": "Engineer", "研究与写作": "Research & Writing", "工作台": "Workbench",
    "ARIS 工作包已准备": "ARIS work packet ready",
    "已取消启动，未创建工作台。": "Startup cancelled; no workbench was created.",
    "无法创建项目目录：{error}": "Cannot create project directory: {error}",
    "已保留当前工作台。下次在 superaris 中选择这个项目即可继续。": "The current workbench is preserved. Select this project in superaris next time to continue.",
    "工作台已准备：{project}\n已启动的角色保持原任务。": "Workbench ready: {project}\nStarted roles retain their original tasks.",
    "暂时无法启动工作台：{error}": "Cannot start the workbench yet: {error}",
    "同一 Herdr 会话当前找不到该窗格。": "The pane is currently missing from this Herdr session.",
    "无法核实该窗格；请查看下方命令的实际返回。": "Could not verify the pane. Check the output of the commands below.",
    "窗格存在；当前只观察到其 shell 在前台。": "The pane exists. Its shell was the only foreground process observed.",
    "窗格存在且有前台进程；请核对其身份。": "The pane exists and has foreground processes. Check their identities.",
    "窗格存在，观察到 {kind} 前台进程，但 Herdr 未确认原 Agent 身份。": "The pane has a {kind} foreground process. The original agent identity is unverified.",
    "窗格存在；未能读取可确认的前台进程。": "The pane exists. No verifiable foreground process was available.",
    "启动记录已保留。可在当前终端运行以下只读命令检查同一会话：": "The startup record was kept. These read-only commands inspect the same session:",
    "Claude Code（CC）": "Claude Code (CC)", "Antigravity（AGY）": "Antigravity (AGY)",
    "仅 Codex（三角色）": "Codex only (three roles)",
    "CC + Codex（三角色）": "CC + Codex (three roles)",
    "CC + Codex + AGY（三角色）": "CC + Codex + AGY (three roles)",
    "请输入上面的选项编号；b 返回项目选择，q 取消。": "Enter an option number; b returns to project selection, q cancels.",
    "\n本机客户端命令：": "\nLocal client commands:",
    "已找到": "found", "未找到": "not found",
    "登录与模型设置由各自客户端处理；CC 使用你的已有配置。": "Each client handles its own login and model settings; CC uses your existing configuration.",
    "工作台宿主": "Workbench host", "Herdr（推荐）": "Herdr (recommended)",
    "宿主：{host}": "Host: {host}",
    "Orca：已找到 CLI；启动时核对原生服务，沿用你的模型与登录配置。": "Orca: CLI found; startup checks the native service and keeps your model and login configuration.",
    "Orca 应用已安装；请打开 Settings → General → Orca CLI 注册命令，再继续这个项目。": "Orca is installed; open Settings → General → Orca CLI to register its command, then resume this project.",
    "原项目 Orca CLI 入口不可用：{path}。请核对原入口，或用 --orca-bin 明确指定可用 CLI 后继续。": "The original project's Orca CLI is unavailable: {path}. Check the recorded entry, or explicitly select a working CLI with --orca-bin before resuming.",
    "Orca CLI 未找到；请从 https://www.onorca.dev/download 安装并打开 Orca，再继续这个项目。": "Orca CLI was not found; install and open Orca from https://www.onorca.dev/download, then resume this project.",
    "请在 Orca 中自行处理原生提示；处理后回到这里选择继续，原会话和选择保持不变。": "Handle the native prompt in Orca, then return here to continue. The original sessions and selections stay unchanged.",
    "已处理原生提示，继续": "Native prompt handled; continue",
    "Herdr：已找到，复用现有服务；需要时建立所选项目工作台。": "Herdr: found; reuse the existing service and create the selected project workbench when needed.",
    "Herdr：未找到；确认启动后会使用官方 Windows 安装器。": "Herdr: not found; confirmed startup will use the official Windows installer.",
    "Herdr：未找到；选择启动后会经现有 Homebrew 安装（brew install herdr）。": "Herdr: not found; starting will install it through existing Homebrew (brew install herdr).",
    "Herdr：未找到，也未找到 Homebrew。请先安装 Herdr TUI 后重试：": "Herdr and Homebrew were not found. Install Herdr TUI, then retry:",
    "https://herdr.dev/tui/docs/install/ （本次不会启动模型或创建项目）": "https://herdr.dev/tui/docs/install/ (No model will start and no project will be created.)",
    "\n{role} / {client} — 模型": "\n{role} / {client} — Model",
    "沿用已有设置": "Keep existing settings", "手动输入模型 ID": "Enter a model ID",
    "{title}（可选型号）": "{title} (optional model)", "模型选择": "Model selection", "模型 ID": "Model ID",
    "请输入原生 CLI 支持的模型 ID，或 b 返回项目选择。": "Enter a model ID supported by the native CLI, or b to return to project selection.",
    "\n分工与布局预览：": "\nRoles and layout preview:",
    "\nSuperARIS · 中文启动向导": "\nSuperARIS · Startup wizard",
    "逐步选择项目、客户端和模型，再预览启动。b 返回项目选择，q 随时取消。": "Choose a project, clients and models, then preview startup. b returns to project selection; q cancels at any time.",
    "当前位置：{path}": "Current directory: {path}",
    "当前位置是 Home 或文件系统根；建议使用独立项目目录，避免把整个目录作为写域。": "This is Home or the filesystem root; use a dedicated project directory to keep the write scope focused.",
    "\n[1/4] 选择项目": "\n[1/4] Choose a project",
    "项目目录（可输入新目录，含空格无需引号）": "Project directory (new paths allowed; spaces need no quotes)",
    "这个路径是文件，请选择一个项目目录。": "This path is a file. Choose a project directory.",
    "已有工作台记录不完整；请核对原项目记录，不会另建 owner。": "The existing workbench record is incomplete. Inspect the original project record; no new owner will be created.",
    "\n发现已有工作台：{name}（保留原负责人、模型、任务和布局）": "\nExisting workbench found: {name} (preserve its owners, models, tasks and layout)",
    "上次启动尚未完成，将继续原先选择的角色；已启动角色不重复派工。": "The previous startup is incomplete. Continue the originally selected roles without dispatching started roles again.",
    "原模型保持": "Original model preserved", "如何继续": "How to continue",
    "继续原工作台": "Resume existing workbench", "更换项目": "Choose another project", "取消": "Cancel",
    "\n[4/4] 恢复摘要": "\n[4/4] Recovery summary",
    "项目：{project}\n操作：继续原负责人和未完事项；保留任务、模型与现有窗口。": "Project: {project}\nAction: resume the original owners and pending work; preserve tasks, models and existing panes.",
    "请选择": "Choose an option", "启动（继续原工作台）": "Start (resume existing workbench)", "返回修改": "Back to edit",
    "待完成启动记录与当前项目不符": "The pending startup record does not match this project",
    "\n[2/4] 客户端组合与模型": "\n[2/4] Clients and models",
    "（缺少 {missing}，暂不可用）": " (missing {missing}; currently unavailable)",
    "自定义团队（分别选择三个角色的客户端）": "Custom team (choose a client for each role)",
    "前三项是推荐预设；也可自定义每个角色。": "The first three are recommended presets; you can also customize each role.",
    "未找到可用的 Agent 客户端。请安装所选工作台支持的客户端中至少一种，并完成其原生登录。": "No agent client was found. Install and sign in to at least one client supported by the selected workbench.",
    "（未找到，暂不可用）": " (not found; currently unavailable)",
    "{role} — 客户端": "{role} — Client",
    "请选择本机已找到的客户端，或 b 返回项目选择。": "Choose an available local client, or b to return to project selection.",
    "客户端组合": "Client combination",
    "请先安装该组合缺少的客户端并完成原生登录，或选择本机可用组合。": "Install the missing clients and complete their native login, or choose an available combination.",
    "\n[3/4] 分工与工作台": "\n[3/4] Roles and workbench", "工作台名称": "Workbench name",
    "当前填写的任务：{task}": "Current task: {task}", "任务安排": "Task setup",
    "保留当前任务": "Keep current task", "重新填写": "Enter a new task", "清空，进入后再给任务": "Clear task; provide it after entering",
    "新的任务（留空则进入后再给任务）": "New task (leave blank to provide after entering)",
    "本次任务（留空则进入后再给任务）": "Task (leave blank to provide after entering)",
    "\n[4/4] 启动摘要": "\n[4/4] Startup summary", "（启动时创建）": " (created at startup)",
    "项目：{project}{created}": "Project: {project}{created}", "工作台：SuperARIS · {name}": "Workbench: SuperARIS · {name}",
    "项目统筹与验收（协作者目录除外）": "Project coordination and acceptance (excluding collaborator directories)",
    "{scope}（独占）": "{scope} (exclusive)", "沿用 CLI 配置": "Keep CLI configuration",
    "任务：{task}": "Task: {task}", "暂不安排，进入后再告诉主会话": "Not assigned yet; tell the main role after entering",
    "将打开所选工作台，加载项目与 ARIS 技能，并接收协作者后续结果。": "Open the selected workbench, load project context and ARIS skills, and receive collaborators' later results.",
    "CC 收到后续结果时会提示你查看。": "CC will notify you when later results need your attention.",
    "Pi 使用自己的登录和信任设置；后续结果通过通知交付，不会自动输入。": "Pi uses its own login and trust settings; follow-up is delivered by notice, without automatic input.",
    "AGY 默认通过通知收件；Herdr 中显式交给自动化后，可在已验证的空闲空输入框接续。": "AGY receives notices by default; on Herdr, explicit automation ownership enables follow-up in a verified empty idle input.",
    "Orca 中的 AGY 收到后续结果时会提示你查看。": "AGY on Orca will notify you when later results need your attention.",
    "AGY 默认通过通知收件；Rex 中显式交给自动化后，可在已验证的空闲空输入框接续。": "AGY receives notices by default; on Rex, explicit automation ownership enables follow-up in a verified empty idle input.",
    "Rex：已找到 CLI；启动时核对本机服务，沿用你的模型与登录配置。": "Rex: CLI found; startup checks the local server and keeps your model and login configuration.",
    "原项目 Rex CLI 入口不可用：{path}。请核对原入口，或用 --rex-bin 明确指定可用 CLI 后继续。": "The original project's Rex CLI is unavailable: {path}. Check the recorded entry, or explicitly select a working CLI with --rex-bin before resuming.",
    "Rex CLI 未找到；请从 https://www.superlogical.com/rex/ 安装并打开 Rex，再继续这个项目。": "Rex CLI was not found; install and open Rex from https://www.superlogical.com/rex/, then resume this project.",
    "请在 Rex 中自行处理原生提示；处理后回到这里选择继续，原会话和选择保持不变。": "Handle the native prompt in Rex, then return here to continue. The original sessions and selections stay unchanged.",
    "请打开 Rex 并选择会话 {session}（{reason}）。": "Open Rex and select session {session} ({reason}).",
    "启动": "Start", "\n返回项目选择；此前未启动会话或写入项目。": "\nReturning to project selection; no session has started and no project files have been written.",
    "无法读取这个项目：{error}。请重新选择，或 q 取消。": "Cannot read this project: {error}. Choose another project, or q to cancel.",
    "\n正在准备项目、ARIS 技能与所选角色…": "\nPreparing the project, ARIS skills and selected roles…",
    "SuperARIS 启动准备": "SuperARIS startup preparation",
    "请查看 {role} 窗格；原生提示由你处理，其他角色会继续准备。": "Check the {role} pane and handle its native prompt; other roles will continue preparing.",
    "仍需准备角色：{roles}。原选择已保留，请安装相应客户端后继续。": "Roles still need preparation: {roles}. Your selections are preserved; install the required clients, then continue.",
    "SuperARIS 启动未完成": "SuperARIS startup incomplete",
    "启动错误：{error}\n原会话和选择已保留。详情：{path}": "Startup error: {error}\nOriginal sessions and selections are preserved. Details: {path}",
    "SuperARIS 收件已暂停": "SuperARIS receiving paused",
    "主控窗格已回到 Shell，收件已暂停。": "The main pane is back at a shell; receiving is paused.",
    "原主控身份已变化，收件已暂停。": "The original main identity changed; receiving is paused.",
    "暂时无法核实原主控或宿主连接，收件已暂停。": "The original main or host connection cannot currently be verified; receiving is paused.",
    "队友与任务已保留。请查看 {path}；确认原主控与连接后再恢复收件，更换进程需要显式交接。": "Teammates and tasks are preserved. Inspect {path}; verify the original main and connection before resuming receiving. A replacement process needs an explicit handoff.",
    "原会话和选择已保留。退出客户端后可查看启动错误并继续处理。": "The original sessions and selections are preserved. After leaving the client, inspect the startup error and continue.",
    "\n正在进入项目工作台；请自行处理原生提示。启动会在界面保持打开时继续。": "\nEntering the project workbench. Handle native prompts yourself; startup continues while the interface stays open.",
    "客户端仍在等待": "The client is still waiting", "返回工作台处理": "Return to the workbench",
    "结束向导，保留当前会话": "Finish wizard; preserve current sessions",
}


def set_language(value: str) -> None:
    global language
    if value not in {"zh", "en"}:
        raise ValueError(f"Unsupported interface language: {value}")
    language = value


def tr(key: str, *, lang: str | None = None, **values) -> str:
    text = _EN.get(key, key) if (lang or language) == "en" else key
    return text.format(**values) if values else text


ROLE_LABELS = {"main": "主会话：统筹、恢复与验收", "engineer": "工程：实现与事实核查",
               "writer": "研究与写作：方法、论证与正文"}


def role_label(role: str, *, lang: str | None = None) -> str:
    return tr(ROLE_LABELS.get(role, role), lang=lang)


def mathrsi_role_label(role: str, *, lang: str | None = None) -> str:
    return tr({"main": "数学主研", "engineer": "构造与计算", "writer": "证明与推导"}.get(role, role), lang=lang)
