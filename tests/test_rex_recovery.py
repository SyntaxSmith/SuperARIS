"""Exercise the same start command against a live, unavailable or retired fake Rex team."""
import sys
from pathlib import Path

import pytest

from superaris import cli, receiver, runtime, wizard
from superaris.platform import FileLock
from superaris.state import directory, read, write
from tests.rex_support import FakeRex, install
from tests.test_workbench_receiver import wait_until


@pytest.fixture
def workbench(tmp_path, monkeypatch):
    project = tmp_path / "project"
    project.mkdir()
    (project / "HANDOFF.md").write_text("Saved project history.\n", encoding="utf-8")
    fake = FakeRex(tmp_path, project)
    install(monkeypatch, fake)
    start = ["start", str(project), "--no-receiver", "--no-attach"]
    assert cli.main([*start, "--host", "rex", "--rex-bin", str(fake.binary),
                     "--role", "main=agy", "--role", "writer=claude", "--only-role", "main",
                     "--only-role", "writer", "--model", "writer=custom-model", "--write-scope", "writer=notes",
                     "--recovery", "HANDOFF.md", "--task", "Run the original job",
                     "--role-task", "writer=Publish the original report"]) == 0
    return start, fake, directory(project)


def destroy(fake):
    fake.update(lambda state: (state["sessions"].clear(), state["blocks"].clear()))


def test_confirmed_rebuild_preserves_configuration_and_retires_old_dispatch(workbench, monkeypatch):
    start, fake, root = workbench
    old = read(root / "launch.json")
    old["roles"]["writer"]["automation_owned"] = True
    write(root / "launch.json", old)
    handle = root / "handles" / "original.json"
    write(handle, {"id": "original", "active": True, "owner_role": "main"})
    report = root / "reports" / "original" / "0001.json"
    write(report, {"message": "original result"})
    bridge = {"attempts": {"old": {"signal": {"context_role": "writer"}}}}
    write(root / "bridge.json", bridge)
    destroy(fake)
    assert cli.main(start) == 1  # Scripts need explicit consent.
    assert read(root / "launch.json") == old and read(handle)["active"]
    assert not (root / "retired").exists()

    monkeypatch.setattr(sys.stdin, "isatty", lambda: True)
    monkeypatch.setattr(sys.stderr, "isatty", lambda: True)
    monkeypatch.setattr("builtins.input", lambda: "")
    assert cli.main(start) == 0
    assert read(root / "launch.json") == old and len(fake.calls("session.create")) == 1
    monkeypatch.setattr("builtins.input", lambda: "y")
    assert cli.main(start) == 0
    archive, = (root / "retired").iterdir()
    assert read(archive / "launch.json") == old and read(archive / "bridge.json") == bridge
    assert not (root / "bridge.json").exists() and not read(handle)["active"]
    assert read(report) == {"message": "original result"}
    current = read(root / "launch.json")
    assert current["rex_session"] != old["rex_session"] and current["roles"].keys() == old["roles"].keys()
    for name, role in current["roles"].items():
        previous = old["roles"][name]
        assert role["pane_id"] != previous["pane_id"]
        for key in ("harness", "requested_model", "automation_owned"):
            assert role[key] == previous[key]
        for key in ("skills", "recovery", "write_scope"):
            assert role["inputs"][key] == previous["inputs"][key]
        task = role["inputs"]["task"]
        assert "wait for a fresh assignment" in task
        assert previous["inputs"]["task"] not in Path(role["context"]["role_file"]).read_text(encoding="utf-8")
    assert cli.main(start) == 0  # An ordinary retry reuses both new processes.
    assert len(fake.calls("session.create")) == 2 and len(fake.calls("session.new_split")) == 2


@pytest.mark.parametrize("failure", ["offline", "instance", "internal", "only_block_gone", "one_session_survives"])
def test_uncertain_or_partial_loss_keeps_original_binding(workbench, failure):
    start, fake, root = workbench
    old = read(root / "launch.json")
    def change(state):
        if failure == "offline":
            state["available"] = False
        elif failure == "instance":
            state["server"]["instance_id"] = "new-instance"
        elif failure == "internal":
            state["fail_method"] = "session.list_blocks"
        elif failure == "only_block_gone":
            del state["blocks"][old["roles"]["main"]["pane_id"]]
        else:
            old["roles"]["main"]["rex_session"] = "session:gone"
            write(root / "launch.json", old)
    fake.update(change)
    assert cli.main([*start, "--rebuild-missing"]) == 1
    assert read(root / "launch.json") == old and not (root / "retired").exists()
    assert len(fake.calls("session.create")) == 1


def test_wizard_rebuild_uses_same_recovery_as_script(workbench, monkeypatch):
    start, fake, root = workbench
    old = read(root / "launch.json")
    destroy(fake)
    monkeypatch.setattr(sys.stdin, "isatty", lambda: True)
    monkeypatch.setattr(sys.stdout, "isatty", lambda: True)
    monkeypatch.setattr(sys.stderr, "isatty", lambda: True)
    monkeypatch.setattr("builtins.input", lambda: "y")
    monkeypatch.setattr(wizard, "run", lambda: wizard.Selection(start, False, True, "zh"))
    assert cli.main([]) == 0
    assert read(root / "launch.json")["rex_session"] != old["rex_session"]
    assert len(fake.calls("session.create")) == 2


def test_restart_after_archive_resumes_fresh_intent_once(workbench, monkeypatch):
    start, fake, root = workbench
    old = read(root / "launch.json")
    destroy(fake)
    def interrupted(plan, args):
        raise OSError("interrupted before native launch")
    with monkeypatch.context() as patch:
        patch.setattr(runtime, "start", interrupted)
        assert cli.main([*start, "--rebuild-missing"]) == 1
    pending = read(root / "launch.json")["pending_start"]
    assert "--rebuild-missing" not in pending["arguments"]
    assert len(fake.calls("session.create")) == 1
    assert cli.main(start) == 0
    new = read(root / "launch.json")
    assert new["rex_session"] != old["rex_session"] and "pending_start" not in new
    assert len(fake.calls("session.create")) == 2 and len(list((root / "retired").iterdir())) == 1


def test_rebuild_hands_off_to_new_receiver(workbench, monkeypatch):
    start, fake, root = workbench
    project = Path(start[1])
    old_owner = receiver.signature(read(root / "launch.json"))
    write(root / "receiver.json", {"owner": old_owner, "implementation": receiver.implementation()})
    write(root / "receiver-control.json", {"enabled": True})
    destroy(fake)

    lock_path = root / "receiver-owner.lock"
    held = receiver.held
    with FileLock(lock_path) as retiring:
        def release_after_first_probe(path):
            locked = held(path)
            if path == lock_path and retiring.stream is not None:
                assert locked
                retiring.release()
            return locked

        monkeypatch.setattr(receiver, "held", release_after_first_probe)
        try:
            assert cli.main(["start", str(project), "--rebuild-missing", "--no-attach"]) == 0
            new = receiver.status(project)
            assert new["managed_process_alive"] and new["status"] == "running"
            assert new["owner"] == receiver.signature(read(root / "launch.json"))
            assert new["owner"]["rex_session"] != old_owner["rex_session"]
        finally:
            retiring.release()
            receiver.stop(project)
            wait_until(lambda: not held(lock_path))
