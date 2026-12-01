"""Project-owned native sessions and generated launch records."""
from __future__ import annotations

from contextlib import contextmanager
from pathlib import Path
import os
import re
import shutil
import subprocess
import sys

from .client import Herdr, HerdrError, foreground, herdr_error_body, startup_target_diagnostic, verify_owner
from .context import prepare_context
from .delivery import deliver
from .state import directory, launch_lock, read, write
from .dependencies import resolve_aris_repo
from .hosts import client_for_binding, identity_present, new_role_placement, selected_host
from .mathrsi import confirm_profile
from .ui import mathrsi_role_label, tr


def binding(project: Path) -> dict:
    return read(directory(project) / "launch.json", {})


def save_binding(project: Path, value: dict) -> None:
    write(directory(project) / "launch.json", value)


def confirm_research_profile(project: Path, plan: dict) -> dict | None:
    return confirm_profile(project, plan.get("research_profile"), bound=bool(binding(project)))


def verify_caller(client: Herdr, pane: str | None, native: str | None) -> None:
    if not pane:
        return  # Explicit user-invoked launcher is not an agent claiming a managed pane.
    record = client.json("pane", "get", pane)["pane"]
    live = foreground(client.json("pane", "process-info", "--pane", pane)["process_info"])
    if Path(live["cwd"]) != Path.cwd().resolve():
        raise HerdrError("Caller effective cwd differs from the invoking directory; verify the explicit pane association")
    actual = (record.get("agent_session") or {}).get("value")
    if native and actual and native != actual:
        raise HerdrError("Caller native session mismatch")
    if not live.get("pid"):
        raise HerdrError("No caller foreground process evidence; inspect the explicit pane")


def _native_args(kind: str, project: Path, prompt: str | None, model: str | None) -> list[str]:
    args = []
    if model:
        args += ["--model", model]
    if kind == "codex":
        args += ["--cd", str(project)]
    elif kind == "pi" and prompt:
        return [*args, "--", prompt]
    elif kind == "agy" and prompt:
        args += ["--prompt-interactive", prompt]
        return args
    return args + ([prompt] if prompt else [])


def _agent_name(project: Path, role: str, agents: list[dict]) -> str:
    stem = re.sub(r"[^a-z0-9_-]", "-", project.name.lower()).strip("-") or "project"
    base = f"superaris-{role[:8]}-{stem[:10]}"[:30]
    names = {agent.get("name") for agent in agents}
    for number in range(100):
        name = base if number == 0 else f"{base[:28]}-{number}"
        if name not in names:
            return name
    raise HerdrError("No free live agent name; inspect the selected session")


@contextmanager
def _startup_target(client, operation: str, pane: str, kind: str, language: str):
    try:
        yield
    except HerdrError as exc:
        if getattr(client, "host", None) not in {"orca", "rex"}:  # Herdr-only diagnostics.
            diagnostic = startup_target_diagnostic(client, exc, operation, pane, kind, language)
            if diagnostic is not None:
                raise HerdrError(diagnostic) from exc
        raise


def _start_herdr_role(client, record, project, native, language):
    pane, kind = record["pane_id"], record["harness"]
    try:
        with _startup_target(client, "agent start", pane, kind, language):
            client.json("agent", "start", record["name"], "--kind", kind, "--pane", pane,
                        "--timeout", "120000", "--", *native, timeout=125)
    except HerdrError as exc:
        if kind == "codex" or herdr_error_body(exc).get("code") != "timeout":
            raise
        # Non-Codex clients receive the initial prompt in argv. A long first turn
        # can outlast Herdr's readiness wait. Never replay that prompt.
        record["delivery"].update(phase="unknown", error=str(exc))
        live = verify_owner(client, record, project)
        if not live["pid"]:
            raise
        record.update(live)  # Keep the verified owner even if startup remains blocked.
        if live["status"] != "working":
            raise
        return record
    with _startup_target(client, "agent get", pane, kind, language):
        return verify_owner(client, record, project)


def start(plan: dict, args, *, stop_event=None) -> dict:
    project = Path(plan["project"])
    with launch_lock(project):
        old = binding(project)
        profile = confirm_research_profile(project, plan)
        host = selected_host(old, plan.get("host"))
        seed = old or {"host": host, "session": plan["session"]}
        client = client_for_binding(seed, project, args.herdr_bin, orca_bin=getattr(args, "orca_bin", None),
                                    rex_bin=getattr(args, "rex_bin", None), herdr_factory=Herdr)
        if host == "herdr" and old and old["session"] != plan["session"]:
            raise ValueError(f"Project already bound to session {old['session']!r}; use that explicit session")
        aris_repo = resolve_aris_repo(getattr(args, "aris_repo", None) or os.environ.get("SUPERARIS_ARIS_REPO") or old.get("aris_repo"))
        if host == "orca":
            client.ensure_startable(new=not old.get("roles"))
            if args.caller_pane or args.caller_native_session:
                raise ValueError("Herdr caller identity cannot authorize an Orca terminal; use its explicit owner handle")
        elif host == "rex":
            # An unstarted team may pin a new local server; recorded blocks may not.
            server = client.ensure_ready(new=not old.get("roles"))
            if args.caller_pane or args.caller_native_session:
                raise ValueError("Herdr caller identity cannot authorize a Rex block; use its explicit owner block")
        else:
            client.ensure(directory(project) / "server.log", install=not args.no_install)
            verify_caller(client, args.caller_pane, args.caller_native_session)
        current = old or {"project": str(project), "session": plan["session"], "roles": {}, "preset": plan["preset"]}
        if profile is not None:
            current["research_profile"] = profile
        brand = "MathRSI" if (profile or current.get("research_profile") or {}).get("profile") == "mathrsi" else "SuperARIS"
        language = current.get("ui_language") or "en"
        current["aris_repo"] = str(aris_repo)
        if host == "orca":
            current.update(host="orca", orca_bin=client.binary, execution_environment="local")
            workspace = client.ensure_workspace()
            current["worktree_selector"] = "id:" + workspace["worktreeId"]
            client.bound = current
        elif host == "rex":
            current.update(host="rex", rex_bin=client.binary, execution_environment="local", rex_server=server["endpoint"],
                           rex_instance=server["instance_id"], rex_host=server["host_id"])
            client.bind(current)
        if args.owner and "main" not in current["roles"]:
            if host == "orca":
                terminal = client.terminal(args.owner)
                kind = {"codex": "codex", "claude": "claude", "antigravity": "agy"}.get(terminal.get("agentIdentity"))
                if not kind:
                    raise HerdrError("Selected Orca owner is not a supported native terminal agent")
                agent = {"pane_id": args.owner, "agent": kind}
            elif host == "rex":
                described = client.describe(args.owner)
                agent = {"pane_id": args.owner, "agent": described["kind"]}
            else:
                agent = client.json("agent", "get", args.owner)["agent"]
            candidate = {"pane_id": agent["pane_id"], "harness": agent["agent"],
                         "automation_owned": False, "created": False}
            current["roles"]["main"] = verify_owner(client, candidate, project)
            save_binding(project, current)
        if not current["roles"].get("main"):
            # Discover a single existing project owner by process/cwd, never by label alone.
            candidates = []
            for agent in client.snapshot().get("agents", []):
                try:
                    candidate = verify_owner(client, {"pane_id": agent["pane_id"], "harness": agent["agent"],
                                                      "automation_owned": False, "created": False}, project)
                except HerdrError:
                    continue
                candidates.append(candidate)
            if len(candidates) > 1:
                raise ValueError("Several live agents share this project; select the owner with --owner")
            if candidates:
                current["roles"]["main"] = candidates[0]
                save_binding(project, current)
        actions = []
        explicit_tasks = {value.split("=", 1)[0] for value in args.role_task}
        explicit_scopes = {value.split("=", 1)[0] for value in args.write_scope}
        selected_roles = [dict(item) for item in plan["roles"]]
        if current["roles"].get("main") and not any(item["role"] == "main" and item["active"] for item in selected_roles):
            selected_roles = [item for item in selected_roles if item["role"] != "main"]
            selected_roles.insert(0, {"role": "main", "harness": current["roles"]["main"]["harness"],
                                     "active": True, "model": None, "task": plan["task"], "write_scope": str(project)})
        pending_roles = {item["role"]: item for item in current.get("pending_start", {}).get("roles", [])}
        for item in selected_roles:
            previous = current["roles"].get(item["role"], {}).get("inputs", {}) or pending_roles.get(item["role"], {})
            if item["role"] not in explicit_tasks and (item["role"] != "main" or args.task is None):
                item["task"] = previous.get("task", item["task"])
            if item["role"] not in explicit_scopes:
                item["write_scope"] = previous.get("write_scope", item["write_scope"])
            item["skills"] = args.skill or previous.get("skills", plan["skills"])
            item["recovery"] = [] if args.clear_recovery else args.recovery or previous.get("recovery", [])
        # An inactive existing writer still owns its recorded scope. Only an
        # explicit handoff can release it; another preset is not a handoff.
        occupied = {name: {"role": name, "write_scope": record.get("inputs", {}).get("write_scope", str(project))}
                    for name, record in current["roles"].items() if name != "main"}
        occupied.update({item["role"]: item for item in selected_roles if item["active"] and item["role"] != "main"})
        collaborator_scopes = list(occupied.values())
        for item in plan["roles"]:
            if not Path(item["write_scope"]).is_relative_to(project):
                raise ValueError("Role write scope must be inside the selected project")
        for index, item in enumerate(collaborator_scopes):
            for other in collaborator_scopes[index + 1:]:
                first, second = Path(item["write_scope"]), Path(other["write_scope"])
                if first.is_relative_to(second) or second.is_relative_to(first):
                    raise ValueError("Collaborator write scopes overlap; assign disjoint directories or worktrees")
        if not current.get("pending_start") and any(
                item["active"] and item["role"] not in current["roles"] for item in selected_roles):
            # Record the complete confirmed team before a native start can
            # create a process and lose its response. A partial binding alone
            # is not evidence that the original team had only one role.
            current["pending_start"] = {
                "arguments": args.start_arguments,
                **({"host": "orca", "execution_environment": "local", "orca_bin": client.binary,
                    "worktree_selector": current["worktree_selector"]} if host == "orca" else {}),
                "roles": [dict(item) for item in selected_roles if item["active"]],
            }
            save_binding(project, current)
        if host == "orca" and current.get("pending_start"):
            # A wizard may have saved the confirmed intent before runtime
            # discovery. Add its actual route without replacing its choices.
            current["pending_start"].update(host="orca", execution_environment="local",
                                            orca_bin=client.binary, worktree_selector=current["worktree_selector"])
            save_binding(project, current)
        for selected in selected_roles:
            if stop_event is not None and stop_event.is_set():
                actions.append({"action": "startup_paused"})
                break
            if not selected["active"]:
                continue
            role, kind = selected["role"], selected["harness"]
            existing = current["roles"].get(role)
            inputs = {"task": selected["task"], "skills": selected["skills"], "recovery": selected["recovery"],
                      "write_scope": selected["write_scope"]}
            if role == "main" and collaborator_scopes:
                inputs["excluded_scopes"] = [item["write_scope"] for item in collaborator_scopes]
            if existing:
                if host in {"orca", "rex"} and not existing.get("pane_id"):
                    raise HerdrError(f"Original {host.capitalize()} launch outcome is unknown; inspect its saved receipt and workspace before recovering this role")
                with _startup_target(client, "agent get", existing["pane_id"], existing["harness"], language):
                    live = verify_owner(client, existing, project)
                current["roles"][role] = live
                if existing.get("delivery", {}).get("phase") in {"attempting", "unknown"}:
                    actions.append({"role": role, "action": "pending_unknown", "delivery": existing["delivery"]})
                    current["roles"][role] = live
                    continue
                if existing.get("inputs") != inputs:
                    context = prepare_context(project, role, live["harness"], selected["task"], selected["skills"],
                                              selected["recovery"], aris_repo, [selected["write_scope"]], **({"workbench_host": host} if host != "herdr" else {}))
                    _exclude_writers(context, role, collaborator_scopes)
                    live.update(context=context, inputs=inputs, pending_context=context["packet"],
                                delivery={"phase": "prepared", "packet": context["packet"]})
                    live.pop("bootstrap_pending", None)  # First-input permission belonged to the old packet.
                    current["roles"][role] = live
                    save_binding(project, current)
                    delivery = _submit_context(client, project, current, role)
                    actions.append({"role": role, "action": "context_updated", "packet": context["packet"], **delivery})
                else:
                    if live.get("delivery", {}).get("phase") == "prepared" or (
                            live.get("bootstrap_pending") and live.get("delivery", {}).get("phase") == "visible_notice"):
                        initial = bool(live.pop("bootstrap_pending", False))
                        save_binding(project, current)
                        delivery = _submit_context(client, project, current, role, initial=initial)
                        actions.append({"role": role, "action": "context_delivery", **delivery})
                    else:
                        actions.append({"role": role, "action": "reused", "pane_id": existing["pane_id"],
                                        "pending_context": existing.get("pending_context"), "delivery": existing.get("delivery")})
                current["roles"][role] = live
                continue
            if host in {"herdr", "rex"} and not shutil.which(kind):
                if role == "main":
                    raise ValueError(f"Selected main harness is missing: {kind}; complete its native installation/login")
                actions.append({"role": role, "action": "unavailable", "reason": f"missing {kind} CLI"})
                continue
            Path(selected["write_scope"]).mkdir(parents=True, exist_ok=True)
            context = prepare_context(project, role, kind, selected["task"], selected["skills"],
                                      selected["recovery"], aris_repo, [selected["write_scope"]], **({"workbench_host": host} if host != "herdr" else {}))
            _exclude_writers(context, role, collaborator_scopes)
            harness_label = {"codex": "Codex", "claude": "Claude Code", "agy": "Antigravity", "pi": "Pi"}[kind]
            if host == "orca":
                record = {"host": "orca", "harness": kind, "created": True,
                          "automation_owned": args.automation_owned, "context": context,
                          "requested_model": selected["model"], "status": "starting", "inputs": inputs,
                          "pending_context": context["packet"],
                          "delivery": {"phase": "attempting", "packet": context["packet"]},
                          "launch_phase": "attempting"}
                current["roles"][role] = record
                save_binding(project, current)
                try:
                    response = client.launch_agent(kind, selected["model"], context["prompt"])
                    record["launch_receipt"] = response
                    result = response.get("result", {})
                    outcome = result.get("outcome", {})
                    if result.get("operationId"):
                        record["operation_id"] = result["operationId"]
                    if outcome.get("kind") != "terminal" or not outcome.get("handle"):
                        raise HerdrError("Orca did not return a terminal handle; inspect the original launch receipt")
                    record["pane_id"] = outcome["handle"]
                    if response.get("_meta", {}).get("runtimeId"):
                        record["runtime_id"] = response["_meta"]["runtimeId"]
                    record["launch_phase"] = "launched"
                    prompt_receipt = result.get("prompt", {})
                    record["delivery"].update(
                        phase="submitted" if prompt_receipt.get("delivery") == "submit" and
                        prompt_receipt.get("outcome") == "handed-to-terminal" else "unknown",
                        receipt=response)
                    save_binding(project, current)
                    current["roles"][role] = (client.wait_owner(record, project, on_observed=lambda: save_binding(project, current)) if hasattr(client, "wait_owner")
                                               else verify_owner(client, record, project))
                except (HerdrError, OSError) as exc:
                    if record["launch_phase"] == "attempting":
                        record["launch_phase"] = "unknown"
                    if record["delivery"]["phase"] == "attempting":
                        record["delivery"]["phase"] = "unknown"
                    record["launch_error"] = str(exc)
                    native_response = getattr(exc, "response", None)
                    if native_response:
                        record["launch_receipt"] = native_response
                        operation = (native_response.get("result", {}).get("operationId") or
                                     native_response.get("error", {}).get("data", {}).get("operationId"))
                        if operation:
                            record["operation_id"] = operation
                    save_binding(project, current)
                    raise
                record = current["roles"][role]
                if brand == "MathRSI" and hasattr(client, "rename_terminal"):
                    title = f"{brand} · {mathrsi_role_label(role, lang=language)} · {harness_label}"
                    try:
                        record["title_receipt"] = client.rename_terminal(record["pane_id"], title)
                    except (HerdrError, OSError) as exc:
                        # A cosmetic failure leaves the native launch result intact.
                        record["title_warning"] = str(exc)
                save_binding(project, current)
                actions.append({"role": role, "action": "started", "pane_id": record["pane_id"],
                                "packet": context["packet"], "launch_receipt": response})
                continue
            ui_language = current.get("ui_language")
            role_title, workbench_title = role, "Workbench"
            if ui_language in {"zh", "en"}:
                role_title = tr({"main": "主会话", "engineer": "工程", "writer": "研究与写作"}.get(role, role), lang=ui_language)
                workbench_title = tr("工作台", lang=ui_language)
            if brand == "MathRSI":
                role_title = mathrsi_role_label(role, lang=language)
            display_name = f"{brand} · {args.name}" if getattr(args, "name", None) else f"{brand} {project.name}"
            placement = new_role_placement(current, role, host)
            if host == "rex":
                pane, name = None, f"{role_title} · {harness_label}"
            else:
                if placement is None:
                    created = client.json("workspace", "create", "--cwd", str(project), "--label", display_name,
                                          "--env", f"ARIS_REPO={aris_repo}", "--no-focus")
                    current["workspace_id"] = created["workspace"]["workspace_id"]
                    tab = created["tab"]["tab_id"]
                    current["tab_id"] = tab
                    client.json("tab", "rename", tab, f"{brand} · {workbench_title}")
                    pane_info = created["root_pane"]
                elif placement == "tab":
                    created = client.json("tab", "create", "--workspace", current["workspace_id"], "--cwd", str(project), "--label", f"{brand} · {role_title}", "--no-focus")
                    pane_info = created["root_pane"]
                else:
                    split_from, direction = placement
                    created = client.json("pane", "split", split_from, "--direction", direction, "--cwd", str(project), "--no-focus")
                    pane_info = created["pane"]
                pane = pane_info["pane_id"]
                client.json("pane", "rename", pane, f"{role_title} · {harness_label}")
                name = _agent_name(project, role, client.snapshot().get("agents", []))
            record = {"pane_id": pane, "harness": kind, "name": name, "created": True,
                      "automation_owned": args.automation_owned, "context": context,
                      "requested_model": selected["model"], "status": "starting", "inputs": inputs,
                      "bootstrap_pending": kind == "codex",
                      "pending_context": context["packet"], "delivery": {"phase": "prepared", "packet": context["packet"]}}
            if host == "rex":
                record.update(host="rex", launch_phase="attempting")
            elif pane_info.get("terminal_id"):
                record["terminal_id"] = pane_info["terminal_id"]
            current["roles"][role] = record
            save_binding(project, current)  # Retain delivery target before starting; never duplicate after timeout.
            try:
                if kind != "codex":
                    record["delivery"]["phase"] = "attempting"
                    save_binding(project, current)
                native = _native_args(kind, project, None if kind == "codex" else context["prompt"], selected["model"])
                if host == "rex":
                    # Rex resolves relative commands in the project; pin the CLI checked above.
                    record.update(client.launch_agent(current, placement, [os.path.abspath(shutil.which(kind)), *native], name,
                                                      session_label=display_name, window_label=f"{brand} · {workbench_title}"),
                                  launch_phase="launched")
                    pane = record["pane_id"]
                    save_binding(project, current)
                    current["roles"][role] = client.wait_owner(record, project)
                else:
                    current["roles"][role] = _start_herdr_role(client, record, project, native, language)
                if kind == "codex":
                    # Separate startup readiness from a potentially long first task.
                    # The brand-new pane has no earlier user input; still inspect its surface.
                    current["roles"][role]["bootstrap_pending"] = False
                    save_binding(project, current)
                    if stop_event is not None and stop_event.is_set():
                        current["roles"][role]["bootstrap_pending"] = True
                        save_binding(project, current)
                        continue
                    submitted = _submit_context(client, project, current, role, initial=True)
                    current["roles"][role]["initial_delivery"] = submitted
                elif current["roles"][role]["delivery"]["phase"] == "attempting":
                    current["roles"][role]["delivery"]["phase"] = "submitted"
            except HerdrError as exc:
                # The CLI may already have launched. Preserve the target and report the real failure.
                if current["roles"][role]["delivery"]["phase"] == "attempting":
                    current["roles"][role]["delivery"]["phase"] = "unknown"
                if current["roles"][role].get("launch_phase") == "attempting":
                    output = getattr(exc, "output", "").strip()  # A launcher may print Rex's receipt, then fail.
                    current["roles"][role].update(launch_phase="unknown", launch_error=str(exc),
                                                  **({"launch_receipt": output} if output else {}))
                save_binding(project, current)
                raise
            save_binding(project, current)
            actions.append({"role": role, "action": "started", "pane_id": pane, "packet": context["packet"]})
        pending = current.get("pending_start")
        if pending and stop_event is None and all(
                identity_present(current["roles"].get(item["role"], {})) for item in pending["roles"]):
            # Membership is now verified. Unknown context delivery remains in
            # each original role record; clearing startup intent is not receipt
            # acceptance. Interactive startup keeps its existing completion path.
            current.pop("pending_start", None)
        save_binding(project, current)
    return {"mode": "running", "project": str(project), "session": current["session"],
            **({"host": host} if host != "herdr" else {}),
            "actions": actions, "roles": current["roles"], "acceptance": "not_evaluated"}


def _exclude_writers(context: dict, role: str, others: list[dict]) -> None:
    if role == "main" and others:
        with Path(context["packet"]).open("a") as packet:
            packet.write("\n## Other active writers (excluded from your write scope)\n\n")
            for other in others:
                packet.write(f"- {other['role']} exclusively owns `{other['write_scope']}`. Delegate or obtain handoff before writing there.\n")


def _submit_context(client, project, current, role, initial=False):
    record = current["roles"][role]
    record["delivery"]["phase"] = "attempting"
    save_binding(project, current)
    try:
        receipt = deliver(client, project, {**record, "automation_owned": True, "_initial_bootstrap": True} if initial else record,
                          record["context"]["prompt"])
    except (HerdrError, OSError) as exc:
        record["delivery"].update(phase="unknown", error=str(exc))
        if getattr(exc, "response", None):
            record["delivery"]["native_response"] = exc.response
        save_binding(project, current)
        raise
    record["delivery"].update(phase=receipt["delivery"], receipt=receipt)
    if receipt.get("revoke_automation"):
        record["automation_owned"] = False
        record["bootstrap_pending"] = False
    elif initial and receipt["delivery"] == "visible_notice":
        record["bootstrap_pending"] = True
    save_binding(project, current)
    return receipt


def control(project: Path, role: str, mode: str, binary: str) -> dict:
    with launch_lock(project):
        current = binding(project)
        if role not in current.get("roles", {}):
            raise ValueError("Unknown project role")
        client = client_for_binding(current, project, binary, herdr_factory=Herdr)
        from .delivery import input_turn
        with input_turn(client, project):  # A Rex sender mid-turn finishes before this handoff returns.
            record = verify_owner(client, current["roles"][role], project)
            record["automation_owned"] = mode == "automation"
            if mode == "human":
                record["bootstrap_pending"] = False
            current["roles"][role] = record
            save_binding(project, current)
        return {"role": role, "mode": mode, "pane_id": record["pane_id"]}


def resolve_delivery(project: Path, args) -> dict:
    from .tasks import local
    evidence = local(project, args.evidence)
    if not evidence.is_file():
        raise ValueError("Inspect actual input/receipt and provide its existing evidence file")
    from .bridge import quiet_listener, resolve_attempt, role_attempt
    handle = args.handle or role_attempt(project, args.role)  # The receiver's attempt is the same delivery.
    if handle:
        with quiet_listener(project), launch_lock(project):
            return resolve_attempt(project, handle, args.resolution, evidence)
    with launch_lock(project):
        if role_attempt(project, args.role) or role_attempt(project, args.role, "settles"):
            # A receiver began delivering it, or its known outcome awaits this lock.
            raise ValueError("A receiver is delivering this role's packet; rerun after it records an outcome")
        current = binding(project)
        role = current.get("roles", {}).get(args.role)
        if not role or not role.get("delivery"):
            raise ValueError("No role context delivery to resolve")
        role["delivery"].update(phase="received" if args.resolution == "received" else "prepared", evidence=str(evidence))
        if args.resolution == "received":
            role["pending_context"] = None
            role.pop("bootstrap_pending", None)
        save_binding(project, current)
        return role["delivery"]


def attach(project: Path, binary: str = "herdr") -> int:
    info = binding(project)
    if not info:
        raise ValueError("No workbench binding for this project")
    host = selected_host(info)
    if host in {"orca", "rex"}:
        client = client_for_binding(info, project, binary, herdr_factory=Herdr)
        main = info.get("roles", {}).get("main")
        if not main:
            raise ValueError(f"No recorded {host.capitalize()} main owner to reveal")
        live = verify_owner(client, main, project)
        opened = client.open_ui(live["pane_id"])
        if host == "rex" and not opened.get("selected"):
            print(f"Open Rex and select session {opened['rex_session']} ({opened['reason']}).", file=sys.stderr)
        return 0
    # Receiving was established independently by start(). Detaching this TUI
    # does not stop the original owner, worker or project receiver component.
    return subprocess.call([binary, "--session", info["session"]])
