"""Pre-flight tests for scripts/deploy/release.sh and deploy-gcp.sh --check.

Both scripts run from a temporary copy of the repository layout, with stub
``git``, ``gh`` and ``gcloud``: no real tag, push, login or deploy can happen.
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

DEPLOY_DIR = Path(__file__).resolve().parents[2] / "scripts" / "deploy"
DESCRIBE = "gcloud compute instances describe python-tts-bot --zone us-central1-a --format=value(status)"
NO_PROJECT_ERROR = "ERROR: The required property [project] is not currently set."

GIT_STUB = """
echo "git $*" >> "$CALLS"
case "$*" in
  "rev-parse --abbrev-ref HEAD") echo main ;;
  "rev-parse --quiet --verify "*) exit 1 ;;
  rev-parse*) echo abc1234 ;;
esac
"""

GH_STUB = """
case "$*" in
  "run list --commit "*)
    printf 'Critical Tests\\tcompleted\\tsuccess\\thttps://example.test/run\\n'
    ;;
  "run list --workflow "*) echo 123 ;;
esac
"""

GCLOUD_STUB = """
echo "gcloud $*" >> "$CALLS"
case "$*" in
  "compute instances describe "*)
    if read -r _; then echo "stdin=open" >> "$CALLS"; else echo "stdin=closed" >> "$CALLS"; fi
    [ -z "${STUB_ERROR:-}" ] || { echo "$STUB_ERROR" >&2; exit 1; }
    [ -z "${STUB_WARNING:-}" ] || echo "$STUB_WARNING" >&2
    echo "${STUB_STATUS:-RUNNING}"
    ;;
esac
"""


def _write_stub(path: Path, body: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"#!/usr/bin/env bash\n{body}\n", encoding="utf-8")
    path.chmod(0o755)


def _run_script(
    tmp_path: Path, script_name: str, *args: str, **extra_env: str
) -> tuple[subprocess.CompletedProcess[str], list[str]]:
    # tmp_path is relative here and the script changes directory: a relative
    # PATH entry would silently fall through to the real tools.
    tmp_path = tmp_path.resolve()
    deploy_dir = tmp_path / "scripts" / "deploy"
    deploy_dir.mkdir(parents=True)
    for name in ("release.sh", "deploy-gcp.sh"):
        shutil.copy(DEPLOY_DIR / name, deploy_dir / name)

    version_file = tmp_path / "src" / "__version__.py"
    version_file.parent.mkdir()
    version_file.write_text('__version__ = "9.9.9"\n', encoding="utf-8")

    if script_name != "deploy-gcp.sh" or args != ("--check",):
        ssh_key = tmp_path / ".ssh" / "python-tts-gcp"
        ssh_key.parent.mkdir(parents=True)
        ssh_key.write_text("test private key\n", encoding="utf-8")
        Path(f"{ssh_key}.pub").write_text("ssh-ed25519 AAAA test\n", encoding="utf-8")

    bin_dir = tmp_path / "bin"
    calls = tmp_path / "calls.log"
    _write_stub(bin_dir / "git", GIT_STUB)
    _write_stub(bin_dir / "gh", GH_STUB)
    _write_stub(bin_dir / "gcloud", GCLOUD_STUB)

    result = subprocess.run(
        ["bash", str(deploy_dir / script_name), *args],
        env={
            "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}",
            "CALLS": str(calls),
            # Backstops: a real git or gcloud that slipped through finds no
            # repository and no credentials.
            "HOME": str(tmp_path),
            "CLOUDSDK_CONFIG": str(tmp_path / "no-gcloud-config"),
            "GIT_DIR": str(tmp_path / "no-git-dir"),
            **extra_env,
        },
        # Readable on purpose: the instance lookup must close it itself.
        input="leaked stdin\n",
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    return result, calls.read_text(encoding="utf-8").splitlines() if calls.exists() else []


def _assert_nothing_released(calls: list[str]) -> None:
    assert not [call for call in calls if call.startswith(("git tag", "git push", "gcloud compute ssh"))]


@pytest.mark.parametrize(
    ("stub_env", "expected_error"),
    [
        ({"STUB_ERROR": NO_PROJECT_ERROR}, NO_PROJECT_ERROR),
        ({"STUB_STATUS": "TERMINATED"}, "is TERMINATED, not RUNNING."),
    ],
)
def test_failed_instance_check_stops_before_tagging(
    tmp_path: Path, stub_env: dict[str, str], expected_error: str
) -> None:
    result, calls = _run_script(tmp_path, "release.sh", "--yes", "v9.9.9", **stub_env)

    assert result.returncode == 1
    assert expected_error in result.stderr
    assert "Nothing was tagged." in result.stderr
    assert DESCRIBE in calls
    _assert_nothing_released(calls)


def test_running_instance_is_checked_before_tag_and_push(tmp_path: Path) -> None:
    result, calls = _run_script(tmp_path, "release.sh", "--yes", "v9.9.9")

    assert result.returncode == 0, result.stderr
    assert calls.index(DESCRIBE) < calls.index("git tag v9.9.9 abc1234")
    assert "git push origin refs/tags/v9.9.9" in calls


@pytest.mark.parametrize(
    ("script_name", "args"),
    [
        ("release.sh", ("--yes", "v9.9.9")),
        ("deploy-gcp.sh", ("--check",)),
        ("deploy-gcp.sh", ("v9.9.9",)),
        ("deploy-gcp.sh", ("--rollback",)),
    ],
)
def test_gcloud_warning_does_not_hide_running_status(tmp_path: Path, script_name: str, args: tuple[str, ...]) -> None:
    result, calls = _run_script(tmp_path, script_name, *args, STUB_WARNING="WARNING: something harmless")

    assert result.returncode == 0, result.stderr
    assert DESCRIBE in calls


def test_instance_lookup_gets_no_stdin(tmp_path: Path) -> None:
    result, calls = _run_script(tmp_path, "deploy-gcp.sh", "--check")

    assert result.returncode == 0, result.stderr
    assert calls == [DESCRIBE, "stdin=closed"]


def test_check_honours_target_overrides(tmp_path: Path) -> None:
    result, calls = _run_script(
        tmp_path, "deploy-gcp.sh", "--check", GCP_INSTANCE="vm", GCP_ZONE="zone-a", GCP_PROJECT="proj"
    )

    assert result.returncode == 0, result.stderr
    assert calls[0] == "gcloud compute instances describe vm --zone zone-a --project proj --format=value(status)"


@pytest.mark.parametrize("extra_arg", ["v9.9.9", "--rollback", "--wait"])
def test_check_refuses_deploy_arguments(tmp_path: Path, extra_arg: str) -> None:
    result, calls = _run_script(tmp_path, "deploy-gcp.sh", "--check", extra_arg)

    assert result.returncode == 1
    assert "--check takes no release tag" in result.stderr
    assert calls == []
