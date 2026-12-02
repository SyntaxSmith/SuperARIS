"""The supported workbenches; selection never starts or installs a host."""
from __future__ import annotations

import os
from pathlib import Path
import shutil
import sys


HOSTS = ("herdr", "orca", "rex")
GUI_HOSTS = ("orca", "rex")  # Native apps; startup waits for explicit readback.
HARNESSES = ("codex", "claude", "agy", "pi")


def harnesses_for_host(host: str) -> tuple[str, ...]:
    # Orca's native terminal launcher is a separate, fixed set of integrations.
    return ("codex", "claude", "agy") if host == "orca" else HARNESSES


def selected_host(bound: dict, requested: str | None = None) -> str:
    original = bound.get("host", "herdr") if bound else None
    if original and original not in HOSTS:
        raise ValueError(f"Unknown recorded workbench: {original}; inspect the original binding")
    if requested and original and requested != original:
        raise ValueError(f"This project belongs to {original}; resume its original team instead of switching to {requested}")
    return original or requested or "herdr"


def discover_orca(explicit: str | None = None) -> dict:
    """Find the official bundled launcher without changing PATH/settings.

    Orca's bundled-cli-launcher-path.ts defines resources/bin/orca on macOS,
    resources/bin/orca.exe on Windows, and orca-ide on Linux (GNOME owns orca).
    CLI availability is deliberately separate from runtime/login readiness.
    """
    if explicit:
        candidate = shutil.which(explicit) or (str(Path(explicit).expanduser()) if Path(explicit).expanduser().is_file() else None)
        return {"cli": str(Path(candidate).resolve()) if candidate else None, "app": None, "source": "explicit", "requested": explicit}
    command = shutil.which("orca-ide" if sys.platform.startswith("linux") else "orca")
    if command:
        return {"cli": str(Path(command).resolve()), "app": None, "source": "PATH"}
    configured = os.environ.get("ORCA_CLI_INSTALL_PATH")
    if configured and Path(configured).is_file():
        return {"cli": str(Path(configured).resolve()), "app": None, "source": "official-install-override"}
    app = None
    launchers = []
    if sys.platform == "darwin":
        for root in (Path("/Applications"), Path.home() / "Applications"):
            bundle = root / "Orca.app"
            if bundle.is_dir():
                app = str(bundle)
                launchers.append(bundle / "Contents/Resources/bin/orca")
    elif os.name == "nt":
        for root in (Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData/Local")) / "Programs",
                     Path(os.environ.get("ProgramFiles", "C:/Program Files"))):
            bundle = root / "Orca"
            if bundle.is_dir():
                app = str(bundle)
                launchers.append(bundle / "resources/bin/orca.exe")
    for launcher in launchers:
        if launcher.is_file():
            return {"cli": str(launcher), "app": app, "source": "bundled"}
    return {"cli": None, "app": app, "source": "app-without-cli" if app else "missing"}


def orca_missing_action(found: dict) -> str:
    if found.get("app"):
        return "Open Orca → Settings → General → Orca CLI to register its command, then resume this project."
    return "Install Orca from https://www.onorca.dev/download, open it, then resume this project."


def discover_rex(explicit: str | None = None) -> dict:
    from .rex import discover_rex as discover
    return discover(explicit)


def client_for_binding(bound: dict, project: Path, binary: str = "herdr", *, orca_bin: str | None = None,
                       rex_bin: str | None = None, herdr_factory=None):
    if selected_host(bound) == "orca":
        from .orca import Orca
        return Orca(project, orca_bin or bound.get("orca_bin"), bound)
    if selected_host(bound) == "rex":
        from .rex import Rex
        return Rex(project, rex_bin or bound.get("rex_bin"), bound)
    if herdr_factory is None:
        from .client import Herdr
        herdr_factory = Herdr
    return herdr_factory(bound["session"], binary)


def new_role_placement(bound: dict, role: str, host: str) -> tuple[str, str] | str | None:
    """Choose the next terminal placement for a Herdr or Rex team."""
    container = "rex_session" if host == "rex" else "workspace_id"
    if container not in bound:
        return None
    anchor = next(iter(bound["roles"].values()), None)
    if not anchor or not anchor.get("created"):
        return "tab"  # Keep an adopted user's original layout intact.
    engineer = bound["roles"].get("engineer")
    if role == "writer" and engineer and engineer.get("created"):
        return engineer["pane_id"], "down"
    return anchor["pane_id"], "right"


def select_main_owner(client, project: Path, host: str, owner: str | None) -> dict | None:
    from .client import HerdrError, verify_owner
    if owner:
        if host == "orca":
            kind = {"codex": "codex", "claude": "claude", "antigravity": "agy"}.get(
                client.terminal(owner).get("agentIdentity"))
            if not kind:
                raise HerdrError("Selected Orca owner is not a supported native terminal agent")
        elif host == "rex":
            kind = client.describe(owner)["kind"]
        else:
            agent = client.json("agent", "get", owner)["agent"]
            owner, kind = agent["pane_id"], agent["agent"]
        return verify_owner(client, {"pane_id": owner, "harness": kind,
                                     "automation_owned": False, "created": False}, project)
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
    return next(iter(candidates), None)


def identity_present(role: dict) -> bool:
    if role.get("host") == "orca":
        return bool(role.get("pane_id") and role.get("runtime_id") and role.get("process_incarnation"))
    if role.get("host") == "rex":
        return bool(role.get("pane_id") and role.get("runtime_id") and role.get("pid"))
    return bool(role.get("pid"))


def replay_launcher(arguments: list, host: str, cli: str) -> list:
    """Replay the launcher the readiness check confirmed in place of a different recorded one."""
    usable = lambda path: (discover_rex if host == "rex" else discover_orca)(path).get("cli")
    option, replayed = f"--{host}-bin", list(arguments)
    for index, argument in enumerate(replayed):
        if argument == option and index + 1 < len(replayed) and usable(replayed[index + 1]) != cli:
            replayed[index + 1] = cli
        elif isinstance(argument, str) and argument.startswith(option + "=") and usable(argument.partition("=")[2]) != cli:
            replayed[index] = f"{option}={cli}"
    return replayed
