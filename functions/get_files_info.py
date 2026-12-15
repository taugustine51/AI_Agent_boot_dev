from pathlib import Path

from functions.workspace import resolve_path


def get_files_info(working_directory: str | Path, directory: str = ".") -> str:
    """Return a stable listing without following links to other directories."""
    try:
        path = resolve_path(working_directory, directory)
        if not path.is_dir():
            return f'Error: "{directory}" is not a directory'

        entries = []
        for item in sorted(path.iterdir()):
            if item.is_symlink() or item.is_junction():
                continue
            entries.append(
                f"- {item.name}: file_size={item.stat().st_size} bytes, is_dir={item.is_dir()}"
            )
        return "\n".join(entries)
    except (OSError, ValueError) as exc:
        return f"Error: {exc}"
