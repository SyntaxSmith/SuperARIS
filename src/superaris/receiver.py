"""One project-scoped receiver, lasting only as long as its original owner.

This is a local runtime component, not an owner restarter or global service.
Control and transport metadata live alongside the existing launch/handle files.
"""
from __future__ import annotations

from contextlib import contextmanager
import os
from pathlib import Path
import subprocess
import sys
import time

from .client import Herdr, HerdrError, notify, verify_owner
from .runtime import binding
from .state import directory, read, write
from . import __version__
from .platform import FileLock, LockBusy, detached_process_options
from .hosts import client_for_binding, identity_present, selected_host
from .updater import installed_revision


_REVISION = installed_revision()


REX_IDENTITY = ("runtime_id", "execution_host", "rex_session")


def implementation() -> dict:
    result = {"package": "superaris", "version": __version__, "path": str(Path(__file__).resolve().parent)}
    if _REVISION:
        result["revision"] = _REVISION
    return result


def signature(bound: dict) -> dict:
    main = bound.get("roles", {}).get("main", {})
    identity = {"session": bound.get("session"), **{key: main.get(key) for key in
            ("pane_id", "harness", "pid", "native_session_id")}}
    if selected_host(bound) == "orca":
        identity.update(host="orca", execution_environment=bound.get("execution_environment", "local"),
                        **{key: main.get(key) for key in ("runtime_id", "process_incarnation", "execution_host", "pane_key")})
    elif selected_host(bound) == "rex":
        identity.update(host="rex", execution_environment=bound.get("execution_environment", "local"),
                        **{key: main.get(key) for key in REX_IDENTITY})
    return identity


def same_owner(expected: dict, current: dict) -> bool:
    if expected.get("host", "herdr") != current.get("host", "herdr"):
        return False
    if expected.get("host") == "orca" and any(expected.get(key) != current.get(key) for key in
            ("execution_environment", "runtime_id", "process_incarnation", "execution_host", "pane_key")):
        return False
    if expected.get("host") == "rex" and any(expected.get(key) != current.get(key) for key in
            ("execution_environment", *REX_IDENTITY)):
        return False
    if any(expected.get(key) != current.get(key) for key in ("session", "pane_id", "harness", "pid")):
        return False
    before, after = expected.get("native_session_id"), current.get("native_session_id")
    return not (before and after and before != after)


def held(path: Path) -> bool:
    if not path.exists():
        return False
    try:
        with FileLock(path, blocking=False):
            return False
    except LockBusy:
        return True


@contextmanager
def _start_lock(project: Path):
    root = directory(project)
    root.mkdir(parents=True, exist_ok=True)
    with FileLock(root / "receiver-start.lock"):
        yield


def status(project: Path) -> dict:
    root = directory(project)
    record = read(root / "receiver.json", {})
    control = read(root / "receiver-control.json", {"enabled": True})
    return {**record, "enabled": control.get("enabled", True),
            "managed_process_alive": held(root / "receiver-owner.lock"),
            "receiving": held(root / "listen.lock")}


def stop(project: Path) -> dict:
    with _start_lock(project):
        root = directory(project)
        control = read(root / "receiver-control.json", {})
        write(root / "receiver-control.json", {**control, "enabled": False})
    return {**status(project), "requested": "stop", "reason": "explicit_stop"}


def ensure_receiver(project: Path, binary: str = "herdr", enable: bool = False) -> dict:
    """Start/reuse a component independently of whether a TUI client attaches."""
    with _start_lock(project):
        root = directory(project)
        bound = binding(project)
        expected = signature(bound)
        if not expected["session"] or not identity_present(bound.get("roles", {}).get("main", {})):
            raise ValueError("Receiver needs the verified original main process identity")
        verify_owner(client_for_binding(bound, project, binary, herdr_factory=Herdr), bound["roles"]["main"], project)
        control = read(root / "receiver-control.json", {"enabled": True})
        if enable:
            control["enabled"] = True
            write(root / "receiver-control.json", control)
        if not control.get("enabled", True):
            return {**status(project), "action": "disabled"}
        existing = read(root / "receiver.json", {})
        owner_lock = root / "receiver-owner.lock"
        if held(owner_lock):
            if existing.get("implementation") != implementation():
                raise ValueError("An active receiver belongs to another installation. Stop it with its original entry before switching; no second receiver was started.")
            if same_owner(existing.get("owner", {}), expected):
                return {**status(project), "action": "reused"}
            # A rebuilt Rex team can be ready while its old receiver is still exiting.
            if expected.get("host") == "rex":
                deadline = time.monotonic() + 3
                while held(owner_lock) and time.monotonic() < deadline:
                    time.sleep(0.05)
            if held(owner_lock):
                raise ValueError("Previous receiver is ending after owner change; inspect it before starting another")
            if not same_owner(signature(binding(project)), expected):
                raise ValueError("Project owner changed during receiver handoff; run start again")
        generation = str(time.time_ns())
        write(root / "receiver-control.json", {"enabled": True, "generation": generation})
        record = {"generation": generation, "owner": expected, "status": "starting", "implementation": implementation()}
        write(root / "receiver.json", record)
        argv = [sys.executable, "-m", "superaris", "receiver", str(project), "--action", "run",
                "--generation", generation, "--herdr-bin", binary]
        with (root / "receiver.log").open("ab") as output:
            process = subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=output, stderr=output,
                                       **detached_process_options())
        # The child may write its live record immediately; do not overwrite it.
        deadline = time.monotonic() + 3
        while time.monotonic() < deadline:
            live = status(project)
            if (live["managed_process_alive"] and live.get("pid") and live.get("status") == "running") or process.poll() is not None:
                break
            time.sleep(0.03)
        actual = status(project)
        if not actual["managed_process_alive"] or not actual.get("pid") or actual.get("status") != "running":
            raise RuntimeError(f"Project receiver did not remain running; inspect {root / 'receiver.log'}: {actual}")
        return {**actual, "action": "started"}


class ProjectLifetime:
    def __init__(self, project: Path, generation: str, expected_owner: dict):
        self.project, self.generation, self.expected_owner = project, generation, expected_owner
        self.reason = None

    def is_set(self) -> bool:
        control = read(directory(self.project) / "receiver-control.json", {})
        if not control.get("enabled"):
            self.reason = "explicit_stop"
        elif control.get("generation") != self.generation:
            self.reason = "receiver_replaced"
        elif not same_owner(self.expected_owner, signature(binding(self.project))):
            self.reason = "original_owner_changed"
        elif installed_revision() != _REVISION:
            self.reason = "installation_changed"
        return self.reason is not None

    def wait(self, seconds: float) -> bool:
        deadline = time.monotonic() + seconds
        while not self.is_set() and time.monotonic() < deadline:
            time.sleep(min(0.2, max(0, deadline - time.monotonic())))
        return self.is_set()


def _notify_owner_unavailable(project: Path, binary: str, record: dict) -> None:
    """One best-effort host notice per ending generation, never pane input."""
    current = binding(project)
    if (selected_host(current) != "herdr" or record.get("owner_notice") or
            not same_owner(record["owner"], signature(current))):
        return
    from .ui import tr
    lang = current.get("ui_language", "zh")
    state = record["outcome"].get("owner_state", "unverified")
    summary = {
        "shell": "主控窗格已回到 Shell，收件已暂停。",
        "changed": "原主控身份已变化，收件已暂停。",
    }.get(state, "暂时无法核实原主控或宿主连接，收件已暂停。")
    path = directory(project) / "receiver.json"
    text = tr(summary, lang=lang) + "\n" + tr(
        "队友与任务已保留。请查看 {path}；确认原主控与连接后再恢复收件，更换进程需要显式交接。",
        lang=lang, path=path)
    notice = record["owner_notice"] = {"delivery": "attempting"}
    write(path, record)
    try:
        client = client_for_binding(current, project, binary, herdr_factory=Herdr)
        notify(client, tr("SuperARIS 收件已暂停", lang=lang), text)
        notice["delivery"] = "visible_notice"
    except (OSError, ValueError, RuntimeError) as exc:
        # The host may itself be unavailable. Keep the diagnostic; do not
        # retry an unknown notice or restart any owner/server to display it.
        notice.update(delivery="unknown", error=str(exc))
    write(path, record)


def run(project: Path, generation: str, binary: str = "herdr") -> dict:
    """Internal child entry; never recreates a server or a native owner."""
    from .bridge import listen
    root = directory(project)
    record = read(root / "receiver.json", {})
    if record.get("generation") != generation:
        raise ValueError("Receiver generation no longer belongs to this launch")
    lifetime = ProjectLifetime(project, generation, record["owner"])
    try:
        owner_lock = FileLock(root / "receiver-owner.lock", blocking=False).acquire()
    except LockBusy as exc:
        raise ValueError("A managed receiver already owns this project") from exc
    try:
        record.update(pid=os.getpid(), status="running")
        write(root / "receiver.json", record)
        outcome = {"reason": "stopped"}
        try:
            while not lifetime.is_set():
                current = binding(project)
                # Also verify the exact native process while a diagnostic
                # foreground listener temporarily owns listen.lock.
                verify_owner(client_for_binding(current, project, binary, herdr_factory=Herdr), current["roles"]["main"], project)
                try:
                    outcome = listen(project, binary, duration=None, interval=2, stop_event=lifetime)
                    if outcome.get("reason") == "unknown_requires_inspection":
                        # Remain available for explicit receipt resolution. This
                        # only checks local state/native identity, never an LLM.
                        lifetime.wait(2)
                        continue
                    break
                except ValueError as exc:
                    if "Another receiver" not in str(exc):
                        raise
                    lifetime.wait(1)
            outcome["reason"] = lifetime.reason or outcome["reason"]
        except (OSError, ValueError, HerdrError) as exc:
            outcome = {"reason": "owner_or_server_unavailable", "error": str(exc),
                       "owner_state": getattr(exc, "owner_state", "unverified")}
        finally:
            record.update(status="stopped", outcome=outcome)
            write(root / "receiver.json", record)
            if outcome.get("reason") == "owner_or_server_unavailable":
                _notify_owner_unavailable(project, binary, record)
    finally:
        owner_lock.release()
    return record
