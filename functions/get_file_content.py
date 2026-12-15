from pathlib import Path

from functions.workspace import resolve_path

MAX_CHARS = 10_000


def get_file_content(working_directory: str | Path, file_path: str) -> str:
    """Read one extra character to distinguish a full read from a truncated one."""
    try:
        path = resolve_path(working_directory, file_path)
        if not path.is_file():
            return f'Error: File not found or is not a regular file: "{file_path}"'

        with path.open(encoding="utf-8") as file:
            content = file.read(MAX_CHARS + 1)
        if len(content) > MAX_CHARS:
            notice = f'[...File "{file_path}" truncated at {MAX_CHARS} characters]'
            return content[:MAX_CHARS] + notice
        return content
    except (OSError, ValueError) as exc:
        return f"Error: {exc}"
