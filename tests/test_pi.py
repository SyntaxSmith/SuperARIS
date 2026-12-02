"""Pi launch and recovery without invoking a provider or typing in a live pane."""
import json
from pathlib import Path

import pytest

from superaris import cli, runtime
from superaris.bridge import _pending_signals
from superaris.client import Herdr, HerdrError, foreground, verify_owner
from superaris.context import prepare_context
from superaris.rex import Rex
from tests.support import make_aris_repo
from tests.test_aris_workbench import fake_herdr, project, start  # noqa: F401
from tests.test_rex_runtime import commands_of, rex_project  # noqa: F401


@pytest.mark.parametrize("host", ["herdr", "rex", "orca"])
def test_pi_plan_respects_supported_hosts_without_writes(tmp_path, host):
    args = cli.parser().parse_args(["start", str(tmp_path), "--host", host,
                                   "--role", "writer=pi", "--model", "writer=custom/model:high", "--plan"])
    if host == "orca":
        with pytest.raises(ValueError, match="Pi is not supported on the orca workbench"):
            cli.make_plan(args)
    else:
        main, engineer, writer = cli.make_plan(args)["roles"]
        assert [r["harness"] for r in (main, engineer, writer)] == ["codex", "codex", "pi"]
        assert writer["model"] == "custom/model:high"
    assert list(tmp_path.iterdir()) == []


def test_pi_context_resolves_user_skills_without_bypassing_project_trust(tmp_path, monkeypatch):
    project = tmp_path / "work"
    project.mkdir()
    instructions = project / "CLAUDE.md"  # Pi uses it when AGENTS.md is absent.
    instructions.write_text("Existing instructions\n")
    agent = tmp_path / "pi-config"
    monkeypatch.setenv("PI_CODING_AGENT_DIR", str(agent))
    repo = make_aris_repo(tmp_path / "aris")
    for root, skill, text in ((project / ".pi/skills", "project-agent", "Unapproved coordination skill"),
                              (project / ".agents/skills", "research-refine", "Unapproved workflow skill"),
                              (agent / "skills", "paper-write", "user Pi skill"),
                              (repo / "skills/skills-codex", "research-refine", "ARIS fallback")):
        file = root / skill / "SKILL.md"
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text)

    prepared = prepare_context(project, "main", "pi", "Existing assignment",
                               ["paper-write", "research-refine-pipeline"], repo=repo)
    assert prepared["startup_entry"] == str(instructions)
    assert not (project / "AGENTS.md").exists()
    assert instructions.read_text().startswith("Existing instructions\n")
    assert ".aris/workbench/RECOVERY.md" in instructions.read_text()
    assert "# Project Agent" in Path(prepared["skill_index"]["project-agent"]).read_text()
    for skill, text in (("paper-write", "user Pi skill"), ("research-refine", "ARIS fallback")):
        assert Path(prepared["skill_index"][skill]).read_text() == text
    assert "experiment-plan" in prepared["skill_index"]
    assert (agent / "skills/paper-write/SKILL.md").read_text() == "user Pi skill"


def test_pi_does_not_activate_an_empty_override_for_codex(tmp_path):
    project = tmp_path / "work"
    project.mkdir()
    repo = make_aris_repo(tmp_path / "aris")
    override = project / "AGENTS.override.md"
    override.touch()
    agents = project / "AGENTS.md"
    agents.write_text("Original Codex instructions\n")

    pi = prepare_context(project, "main", "pi", "Existing assignment", [], repo=repo)
    codex = prepare_context(project, "engineer", "codex", "Wait", [], repo=repo)
    assert pi["packet"] in pi["prompt"]
    assert override.read_bytes() == b""
    assert codex["startup_entry"] == str(agents)
    assert agents.read_text().startswith("Original Codex instructions\n")


@pytest.mark.parametrize("argv", [["pi"], ["node", "/lib/node_modules/@earendil-works/pi-coding-agent/dist/bundle/cli.js"]])
def test_pi_herdr_foreground_handles_legacy_full_argv(tmp_path, argv):
    process = {"argv": argv, "cwd": str(tmp_path), "pid": 123}
    assert foreground({"foreground_processes": [process]}) == {"kind": "pi", "cwd": str(tmp_path), "pid": 123}
    for script in ("cli.js", "pi.js"):
        with pytest.raises(HerdrError, match="recognizable foreground agent"):
            foreground({"foreground_processes": [{**process, "argv": ["node", f"/unrelated/{script}"]}]}, "pi")


def test_pi_herdr_launch_reentry_and_followup_notice(project, fake_herdr):
    model = "custom/model:high"
    first = start(project, fake_herdr, "--only-role", "main", "--role", "main=pi", "--model", f"main={model}",
                  "--automation-owned")
    assert first.returncode == 0, first.stderr
    main = runtime.binding(project)["roles"]["main"]
    assert main["harness"] == "pi" and main["pid"] and main["delivery"]["phase"] == "submitted"
    assert main["inputs"]["task"] and str(project / "AGENTS.md") in main["context"]["startup_files"]
    update = start(project, fake_herdr, "--task", "Read the revised assignment")
    assert update.returncode == 0, update.stderr
    current = runtime.binding(project)["roles"]["main"]
    assert current["pid"] == main["pid"] and current["pane_id"] == main["pane_id"]
    assert current["requested_model"] == model and current["delivery"]["phase"] == "visible_notice"
    commands = json.loads(fake_herdr["state"].read_text())["commands"]
    launch, = [cmd for cmd in commands if cmd[:2] == ["agent", "start"]]
    assert launch[-5:] == ["--", "--model", model, "--", main["context"]["prompt"]]
    assert not any(cmd[:2] in (["agent", "read"], ["agent", "prompt"], ["agent", "send-keys"]) for cmd in commands)
    assert any(cmd[:2] == ["notification", "show"] for cmd in commands)
    assert current["automation_owned"]
    assert not _pending_signals(project, Herdr("isolated-test", str(fake_herdr["binary"])))


def test_pi_herdr_timeout_preserves_the_verified_owner(project, fake_herdr):
    path = fake_herdr["state"]
    state = json.loads(path.read_text())
    state["timeout_pi_status"] = "blocked"
    path.write_text(json.dumps(state))

    first = start(project, fake_herdr, "--only-role", "main", "--role", "main=pi")
    assert first.returncode != 0 and "timed out waiting for agent startup" in first.stderr
    main = runtime.binding(project)["roles"]["main"]
    assert main["pid"] and main["delivery"]["phase"] == "unknown"
    state = json.loads(path.read_text())
    state["agents"][main["name"]]["pid"] += 1
    path.write_text(json.dumps(state))

    retry = start(project, fake_herdr)
    assert retry.returncode != 0 and "Foreground process changed" in retry.stderr
    assert runtime.binding(project)["roles"]["main"]["pid"] == main["pid"]
    commands = json.loads(path.read_text())["commands"]
    assert sum(cmd[:2] == ["agent", "start"] for cmd in commands) == 1
    assert not any(cmd[:2] == ["agent", "prompt"] for cmd in commands)


def test_pi_rex_launch_and_status_from_the_same_process(rex_project):
    project, fake, start_rex = rex_project
    _, args = start_rex("--only-role", "main", "--role", "main=pi", "--model", "main=custom/model:high",
                        "--automation-owned")
    bound = runtime.binding(project)
    main = bound["roles"]["main"]
    command, = commands_of(fake, "session.create")
    assert Path(command[0]).stem == "pi"
    assert command[1:] == ["--model", "custom/model:high", "--", main["context"]["prompt"]]
    assert main["harness"] == "pi" and main["status"] == "idle"

    def node_process(state):
        block = state["blocks"][main["pane_id"]]
        block["process"]["foreground"].update(name="node", argv0="node", path="/bin/node")
    fake.update(node_process)
    client = Rex(project, args.rex_bin, bound)
    assert verify_owner(client, main, project)["pid"] == main["pid"]
    args.task = "New assignment"
    runtime.start(cli.make_plan(args), args)
    updated = runtime.binding(project)["roles"]["main"]
    assert updated["pid"] == main["pid"] and updated["delivery"]["phase"] == "visible_notice"
    assert len(fake.calls("session.create")) == 1
    assert not fake.calls("block.event")
    assert updated["context"]["prompt"] in (project / ".aris/workbench/NOTICES.md").read_text(encoding="utf-8")

    def stale_status(state):
        state["blocks"][main["pane_id"]]["records"][0]["owner"]["pid"] += 1
    fake.update(stale_status)
    with pytest.raises(HerdrError, match="recognizable foreground agent"):
        verify_owner(client, main, project)


@pytest.mark.parametrize("relative", [False, True])
def test_pi_herdr_node_resolves_npm_symlink(tmp_path, relative):
    cli = tmp_path / "node_modules/@mariozechner/pi-coding-agent/dist/cli.js"
    cli.parent.mkdir(parents=True)
    cli.write_text("// installed CLI")
    link = tmp_path / "pi"
    link.symlink_to(cli)
    script = "pi" if relative else str(link)
    process = {"argv": ["node", script], "cwd": str(tmp_path), "pid": 123}
    assert foreground({"foreground_processes": [process]}, "pi")["kind"] == "pi"
    unrelated = tmp_path / "other.js"
    unrelated.write_text("// unrelated")
    link.unlink()
    link.symlink_to(unrelated)
    with pytest.raises(HerdrError):
        foreground({"foreground_processes": [process]}, "pi")


@pytest.mark.parametrize("script", ["/x/pi-coding-agent/other/cli.js",
                                     "/x/not-pi-coding-agent/dist/cli.js",
                                     "/x/pi-coding-agent/dist/pi.js"])
def test_pi_herdr_rejects_unrelated_node_scripts(tmp_path, script):
    with pytest.raises(HerdrError):
        foreground({"foreground_processes": [{"argv": ["node", script],
                    "cwd": str(tmp_path), "pid": 123}]}, "pi")
