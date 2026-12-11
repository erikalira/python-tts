"""Keep explicit ``typing.Any`` out of ``src/`` and ``app.py``.

``ALLOWANCE`` lists what is not migrated yet. It must match the tree exactly: a
new ``Any`` fails, and removing one forces the number down so it cannot come
back. See ``openspec/changes/eliminate-explicit-any``.
"""

from __future__ import annotations

import ast
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]

_TYPING_MODULES = ("typing", "typing_extensions")

ALLOWANCE: dict[str, int] = {
    "src/bot_runtime/container.py": 4,
    "src/desktop/adapters/system_tray.py": 3,
    "src/desktop/gui/initial_setup_dialog.py": 3,
    "src/desktop/gui/main_window.py": 13,
    "src/desktop/gui/settings_gui_dialog.py": 29,
    "src/infrastructure/audio_queue.py": 2,
    "src/infrastructure/discord/voice_channel.py": 7,
    "src/infrastructure/opentelemetry_runtime.py": 15,
    "src/infrastructure/persistence/interface_language_preferences.py": 2,
    "src/infrastructure/persistence/postgres_storage.py": 2,
    "src/infrastructure/persistence/stream_notifications.py": 2,
    "src/presentation/discord_i18n.py": 1,
    "src/presentation/discord_stream_announcer.py": 1,
}


def _string_annotations(tree: ast.AST):
    """Yield the string constants that a type checker reads as types."""
    for node in ast.walk(tree):
        roots: list[ast.expr | None] = []
        if isinstance(node, ast.arg | ast.AnnAssign):
            roots.append(node.annotation)
        elif isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
            roots.append(node.returns)
        elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "cast":
            roots.extend(node.args[:1])
        for root in roots:
            if root is None:
                continue
            for child in ast.walk(root):
                if isinstance(child, ast.Constant) and isinstance(child.value, str):
                    yield child.value


def _count_explicit_any(source: str) -> int:
    tree = ast.parse(source)
    names = {"Any"}
    modules: set[str] = set(_TYPING_MODULES)
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module in _TYPING_MODULES:
            names.update(alias.asname or alias.name for alias in node.names if alias.name == "Any")
        elif isinstance(node, ast.Import):
            modules.update(alias.asname or alias.name for alias in node.names if alias.name in _TYPING_MODULES)

    def count(root: ast.AST) -> int:
        total = 0
        for node in ast.walk(root):
            if isinstance(node, ast.Name) and node.id in names:
                total += 1
            elif isinstance(node, ast.Attribute) and node.attr == "Any":
                total += isinstance(node.value, ast.Name) and node.value.id in modules
        return total

    total = count(tree)
    for annotation in _string_annotations(tree):
        try:
            parsed = ast.parse(annotation, mode="eval")
        except SyntaxError:
            continue
        total += count(parsed)
    return total


def _current_counts() -> dict[str, int]:
    counts: dict[str, int] = {}
    for path in [REPO_ROOT / "app.py", *sorted((REPO_ROOT / "src").rglob("*.py"))]:
        total = _count_explicit_any(path.read_text(encoding="utf-8"))
        if total:
            counts[path.relative_to(REPO_ROOT).as_posix()] = total
    return counts


def test_explicit_any_matches_the_allowance_exactly():
    counts = _current_counts()
    differences = [
        f"{path}: found {counts.get(path, 0)}, allowed {ALLOWANCE.get(path, 0)}"
        for path in sorted(counts.keys() | ALLOWANCE.keys())
        if counts.get(path, 0) != ALLOWANCE.get(path, 0)
    ]

    assert differences == [], (
        "Explicit Any changed. Name the real type instead of adding one; after removing one, "
        "lower ALLOWANCE:\n" + "\n".join(differences)
    )


def test_counter_sees_every_spelling_of_any():
    """Guards the guard: no spelling may slip past the count."""
    assert _count_explicit_any("from typing import Any\nx: Any = 1") == 1
    assert _count_explicit_any("import typing\nx: typing.Any = 1") == 1
    assert _count_explicit_any("import typing as t\nx: t.Any = 1") == 1
    assert _count_explicit_any("from typing import Any as Loose\nx: Loose = 1") == 1
    assert _count_explicit_any("def f(a: 'list[Any]') -> 'Any': ...") == 2
    assert _count_explicit_any("x = cast('Any', y)") == 1
    assert _count_explicit_any("x: 'typing.Any'") == 1
    assert _count_explicit_any("message = 'Any text'\nx = obj.Any") == 0
