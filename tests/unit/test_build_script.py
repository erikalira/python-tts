"""Static checks on the Windows build script, which CI on Linux cannot run."""

from pathlib import Path

BUILD_SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "build" / "build_clean_architecture.ps1"


def _code_lines() -> str:
    lines = BUILD_SCRIPT.read_text(encoding="utf-8").splitlines()
    return "\n".join(line for line in lines if not line.lstrip().startswith("#"))


def test_build_packages_no_env_file():
    code = _code_lines()

    assert ".env" not in code
    assert "--add-data" not in code


def test_build_bundles_the_windows_credential_backend():
    assert '"--hidden-import", "keyring.backends.Windows"' in _code_lines()
