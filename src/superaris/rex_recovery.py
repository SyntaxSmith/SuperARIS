"""Rebuild a retired Rex workbench after confirming its original sessions are gone."""
from __future__ import annotations

from hashlib import sha256
from pathlib import Path
import sys

from .bridge import quiet_listener
from .rex import Rex, RexError
from .state import directory, launch_lock, read, write
from .ui import tr


def _missing(project, bound, binary):
    roles = bound.get("roles", {})
    if bound.get("project") != str(project) or not all(bound.get(key) for key in ("rex_server", "rex_instance", "rex_host")):
        return False  # Older bindings can still reconnect through their normal role checks.
    if not roles.get("main") or not all(role.get("rex_session") and role.get("pane_id") for role in roles.values()):
        return False  # An incomplete launch can still have an unknown native outcome.
    sessions = {role["rex_session"] for role in roles.values()}
    if bound.get("rex_session"):
        sessions.add(bound["rex_session"])
    client = Rex(project, binary, bound)
    server = client.ensure_ready()
    if (bound["rex_server"], bound["rex_instance"], bound["rex_host"]) != (
            server["endpoint"], server["instance_id"], server["host_id"]):
        raise RexError("Cannot verify the original Rex endpoint, instance and host")
    for session in sorted(sessions):
        try:
            client.api("session.list_blocks", {"session_id": session})
        except RexError as exc:
            if exc.code != "session_not_found":
                raise
        else:
            return False  # Even one surviving session keeps the normal owner checks.
    return True


def _team(bound):
    pending = {item["role"]: item for item in bound.get("pending_start", {}).get("roles", [])}
    roles = bound["roles"]
    result = []
    for name in dict.fromkeys([*pending, *roles]):
        role = roles.get(name, {})
        saved = {**pending.get(name, {}), **role.get("inputs", {})}
        scope = Path(bound["project"])
        if name != "main":
            scope = scope / ".aris" / "workbench" / "outputs" / name
        result.append({
            "role": name, "active": True, "harness": role.get("harness") or saved["harness"],
            "model": role.get("requested_model", saved.get("model")),
            "task": "Read the project context and wait for a fresh assignment before continuing any prior work.",
            "write_scope": saved.get("write_scope", str(scope)),
            "skills": saved.get("skills", ["project-agent"]),
            "recovery": saved.get("recovery", []),
            "automation_owned": role.get("automation_owned", saved.get("automation_owned", False)),
        })
    return result


def _retire(root, bound, arguments):
    team = _team(bound)
    identity = bound["rex_instance"] + "/" + bound["roles"]["main"]["rex_session"]
    archive = root / "retired" / ("rex-" + sha256(identity.encode()).hexdigest()[:16])
    write(archive / "launch.json", bound)
    if (root / "bridge.json").exists():
        (root / "bridge.json").replace(archive / "bridge.json")
    for path in (root / "handles").glob("*.json"):
        handle = read(path)
        if handle["active"]:
            handle.update(active=False, retired_with=str(archive.relative_to(root)))
            write(path, handle)
    current = {key: bound[key] for key in (
        "project", "session", "preset", "host", "ui_language", "research_profile", "aris_repo",
        "execution_environment", "rex_server", "rex_host", "rex_instance", "rex_bin") if key in bound}
    current.update(roles={}, pending_start={"roles": team, "arguments": arguments,
                                           "retired_binding": str(archive.relative_to(root) / "launch.json")})
    write(root / "launch.json", current)  # Publish the new intent last, before any native launch.
    return archive


def prepare_start(args, parser):
    """Return the original start, a confirmed fresh start, or None on cancellation."""
    project = args.project.expanduser().resolve()
    root = directory(project)
    bound = read(root / "launch.json", {})
    if not _missing(project, bound, args.rex_bin):
        return args
    if args.caller_pane or args.caller_native_session:
        raise ValueError("Herdr caller identity cannot authorize a Rex block")
    lang = getattr(args, "ui_language", None) or bound.get("ui_language", "en")
    if not args.rebuild_missing:
        if not (sys.stdin.isatty() and sys.stderr.isatty()):
            raise ValueError(tr("原 Rex 会话已关闭。用 --rebuild-missing 按原配置重建，所有角色将等待新分工。", lang=lang))
        print(tr("原 Rex 会话已关闭。按原配置重建工作台，并让所有角色等待新分工？[y/N]", lang=lang),
              file=sys.stderr, end=" ", flush=True)
        try:
            if input().strip().lower() not in {"y", "yes", "是"}:
                return None
        except (EOFError, KeyboardInterrupt):
            return None
    # Keep invocation controls, but never persist/replay consent, old tasks or an old --owner.
    arguments = ["start", str(project), "--host", "rex", "--session", bound["session"]]
    for flag in ("name", "rex_bin", "aris_repo"):
        if value := getattr(args, flag):
            arguments.extend(["--" + flag.replace("_", "-"), str(value)])
    for flag in ("no_receiver", "no_attach"):
        if getattr(args, flag):
            arguments.append("--" + flag.replace("_", "-"))
    with quiet_listener(project), launch_lock(project):
        if read(root / "launch.json") != bound or not _missing(project, bound, args.rex_bin):
            raise ValueError("The Rex workbench changed during confirmation. Run start again.")
        archive = _retire(root, bound, arguments)
    print(tr("原工作台记录已归档至 {archive}", lang=lang, archive=archive), file=sys.stderr)
    fresh = parser.parse_args(arguments)
    if hasattr(args, "wizard_arguments"):
        fresh.wizard_arguments = arguments
        fresh.wizard_resume_existing = True
        fresh.ui_language = args.ui_language
    return fresh
