"""Pre-flight tests for scripts/deploy/release.sh.

The script runs from a temporary copy of the repository layout, with stub
``git``, ``gh``, ``gcloud`` and ``deploy-gcp.sh``: no real tag, push, login or
deploy can happen.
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

RELEASE_SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "deploy" / "release.sh"
FAKE_TOKEN = "fake-access-token"

GIT_STUB = """
echo "git $*" >> "$CALLS"
case "$*" in
  "rev-parse --abbrev-ref HEAD") echo main ;;
  "rev-parse --quiet --verify "*) exit 1 ;;
  rev-parse*) echo abc1234 ;;
esac
"""


def _write_stub(path: Path, body: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"#!/usr/bin/env bash\n{body}\n", encoding="utf-8")
    path.chmod(0o755)


def _run_release(tmp_path: Path, *, gcloud_exit_code: int) -> tuple[subprocess.CompletedProcess[str], str]:
    # tmp_path is relative here and the script changes directory: a relative
    # PATH entry would silently fall through to the real tools.
    tmp_path = tmp_path.resolve()
    script = tmp_path / "scripts" / "deploy" / "release.sh"
    script.parent.mkdir(parents=True)
    shutil.copy(RELEASE_SCRIPT, script)
    _write_stub(script.parent / "deploy-gcp.sh", "exit 0")

    version_file = tmp_path / "src" / "__version__.py"
    version_file.parent.mkdir()
    version_file.write_text('__version__ = "9.9.9"\n', encoding="utf-8")

    bin_dir = tmp_path / "bin"
    calls = tmp_path / "calls.log"
    _write_stub(bin_dir / "git", GIT_STUB)
    _write_stub(bin_dir / "gh", "exit 0")
    _write_stub(
        bin_dir / "gcloud",
        f"echo {FAKE_TOKEN}\necho {FAKE_TOKEN} >&2\nexit {gcloud_exit_code}",
    )

    result = subprocess.run(
        ["bash", str(script), "--yes", "v9.9.9"],
        env={
            "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}",
            "HOME": str(tmp_path),
            "CALLS": str(calls),
            # Backstop: a real git that slipped through finds no repository.
            "GIT_DIR": str(tmp_path / "no-git-dir"),
        },
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    return result, calls.read_text(encoding="utf-8") if calls.exists() else ""


def test_unauthenticated_gcloud_fails_before_tagging(tmp_path: Path) -> None:
    result, git_calls = _run_release(tmp_path, gcloud_exit_code=1)

    assert result.returncode == 1
    assert "gcloud is not authenticated. Run 'gcloud auth login'." in result.stderr
    assert "git tag" not in git_calls
    assert "git push" not in git_calls
    assert FAKE_TOKEN not in result.stdout + result.stderr


def test_authenticated_gcloud_tags_without_printing_the_token(tmp_path: Path) -> None:
    result, git_calls = _run_release(tmp_path, gcloud_exit_code=0)

    assert result.returncode == 0, result.stderr
    assert "git tag v9.9.9 abc1234" in git_calls
    assert "git push origin refs/tags/v9.9.9" in git_calls
    assert FAKE_TOKEN not in result.stdout + result.stderr
