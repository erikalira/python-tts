"""Tests for scripts/deploy/vm-ci-deploy-gate.sh, the CI deploy key's forced command.

The gate is the only thing the CI deploy key can run on the host, so these
tests pin what it accepts and, above all, what it refuses. ``sudo``, ``curl``
and ``logger`` are stubs: nothing is deployed.
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

pytestmark = pytest.mark.skipif(
    sys.platform == "win32" or shutil.which("bash") is None,
    reason="needs bash and executable shell stubs",
)

GATE = Path(__file__).resolve().parents[2] / "scripts" / "deploy" / "vm-ci-deploy-gate.sh"
REFUSED = 64


@pytest.fixture
def gate(tmp_path):
    # Absolute: the gate changes directory before running anything.
    tmp_path = tmp_path.resolve()
    installed = tmp_path / "gate.sh"
    installed.write_text(
        GATE.read_text(encoding="utf-8").replace("__APP_USER__", "appuser").replace("__APP_DIR__", "/opt/app"),
        encoding="utf-8",
    )
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    # The working directory each stub ran in, to check what sudo inherits.
    cwd_log = tmp_path / "cwd.log"
    for name in ("sudo", "curl"):
        stub = bin_dir / name
        stub.write_text(f'#!/bin/sh\npwd > "{cwd_log}"\necho "{name.upper()} $*"\n', encoding="utf-8")
        stub.chmod(0o755)
    # sshd starts the forced command in the CI account's home.
    home = tmp_path / "home"
    home.mkdir()
    # The audit trail goes to syslog; the stub appends it to a file instead.
    audit_log = tmp_path / "audit.log"
    logger = bin_dir / "logger"
    logger.write_text(f'#!/bin/sh\necho "$*" >> "{audit_log}"\n', encoding="utf-8")
    logger.chmod(0o755)

    def run(request: str | None) -> tuple[subprocess.CompletedProcess[str], str]:
        cwd_log.unlink(missing_ok=True)
        env = {"PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}"}
        if request is not None:
            env["SSH_ORIGINAL_COMMAND"] = request
        result = subprocess.run(
            ["bash", str(installed)], env=env, cwd=home, capture_output=True, text=True, check=False
        )
        audit = audit_log.read_text(encoding="utf-8") if audit_log.exists() else ""
        audit_log.unlink(missing_ok=True)
        return result, audit

    return run


@pytest.fixture
def cwd_log(tmp_path):
    """Where the sudo and curl stubs record the directory they ran in."""
    return tmp_path.resolve() / "cwd.log"


@pytest.mark.parametrize(
    ("request_text", "expected"),
    [
        ("deploy v1.5.0", "SUDO -n -H -u appuser -- /opt/app/scripts/vm-deploy.sh v1.5.0"),
        ("deploy v2.0.0-rc.1", "SUDO -n -H -u appuser -- /opt/app/scripts/vm-deploy.sh v2.0.0-rc.1"),
        ("rollback", "SUDO -n -H -u appuser -- /opt/app/scripts/vm-deploy.sh --rollback"),
        ("health", "CURL --fail --silent --show-error --max-time 10 http://127.0.0.1:10000/health"),
    ],
)
def test_accepted_requests_run_only_the_expected_command(gate, request_text, expected):
    result, audit = gate(request_text)

    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == expected
    if request_text != "health":
        assert audit == f"-t python-tts-ci-deploy -- {request_text}\n"


@pytest.mark.parametrize("request_text", ["deploy v1.5.0", "rollback"])
def test_deploys_do_not_run_in_the_ci_account_home(gate, cwd_log, request_text):
    # The application owner cannot read the CI account's home, and docker
    # compose fails on an unreadable working directory.
    result, _ = gate(request_text)

    assert result.returncode == 0, result.stderr
    assert cwd_log.read_text(encoding="utf-8").strip() == "/"


@pytest.mark.parametrize(
    "request_text",
    [
        None,
        "",
        "bash",
        "sh -c id",
        "deploy",
        "deploy 1.5.0",
        "deploy latest",
        "deploy v1.5",
        "deploy v1.5.0;id",
        "deploy v1.5.0 && id",
        "deploy $(id)",
        "deploy `id`",
        "deploy v1.5.0 extra",
        "deploy v1.5.0\nid",
        "deploy  v1.5.0",
        "deploy ../v1.5.0",
        "rollback now",
        "health now",
        "DEPLOY v1.5.0",
        "scp -t /tmp",
    ],
)
def test_everything_else_is_refused_without_running_anything(gate, request_text):
    result, audit = gate(request_text)

    assert result.returncode == REFUSED
    assert "SUDO" not in result.stdout
    assert "CURL" not in result.stdout
    assert "refused" in result.stderr
    assert audit.startswith("-t python-tts-ci-deploy -- refused request")


def test_placeholders_are_present_for_install_time_substitution():
    source = GATE.read_text(encoding="utf-8")

    assert 'APP_USER="__APP_USER__"' in source
    assert 'APP_DIR="__APP_DIR__"' in source
