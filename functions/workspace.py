"""Resolve tool paths against the bundled calculator, regardless of the CLI's cwd."""

from pathlib import Path

WORKSPACE = Path(__file__).resolve().parents[1] / "calculator"


def resolve_path(working_directory: str | Path, name: str) -> Path:
    root = Path(working_directory).resolve()
    path = Path(name)
    target = (root / path).resolve()
    if path.anchor or not target.is_relative_to(root):
        raise ValueError(f'"{name}" is outside the permitted working directory')
    return target
