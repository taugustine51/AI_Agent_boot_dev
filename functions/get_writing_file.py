from pathlib import Path

from functions.workspace import resolve_path


def write_file(working_directory: str | Path, file_path: str, content: str) -> str:
    """Write UTF-8 text, creating parent directories as needed."""
    try:
        path = resolve_path(working_directory, file_path)
        if path.is_dir():
            return f'Error: Cannot write to "{file_path}" as it is a directory'

        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
    except (OSError, ValueError) as exc:
        return f"Error: {exc}"
