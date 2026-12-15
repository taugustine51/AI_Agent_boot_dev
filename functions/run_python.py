import os
import subprocess
import sys
from pathlib import Path

from functions.workspace import resolve_path

TIMEOUT_SECONDS = 30


def run_python_file(
    working_directory: str | Path, file_path: str, args: list[str] | None = None
) -> str:
    """Run a trusted Python script using the same interpreter as the agent."""
    try:
        path = resolve_path(working_directory, file_path)
        if not path.is_file():
            return f'Error: "{file_path}" does not exist or is not a regular file'
        if path.suffix != ".py":
            return f'Error: "{file_path}" is not a Python file'
        if args is not None and (
            not isinstance(args, list) or not all(isinstance(arg, str) for arg in args)
        ):
            return "Error: args must be a list of strings"

        # Keep API credentials out of the child environment. Python still has
        # the user's normal filesystem permissions, so only run trusted code.
        keep = ("PATH", "SYSTEMROOT", "LANG")
        env = {key: os.environ[key] for key in keep if key in os.environ}
        result = subprocess.run(
            [sys.executable, "-B", str(path), *(args or [])],
            cwd=working_directory,
            env=env,
            capture_output=True,
            text=True,
            timeout=TIMEOUT_SECONDS,
        )
        output = []
        if result.returncode:
            output.append(f"Process exited with code {result.returncode}")
        if result.stderr:
            output.append(f"STDERR:\n{result.stderr.rstrip()}")
        if result.stdout:
            output.append(f"STDOUT:\n{result.stdout.rstrip()}")
        return "\n".join(output) or "No output produced"
    except subprocess.TimeoutExpired:
        return f"Error: Python file timed out after {TIMEOUT_SECONDS} seconds"
    except (OSError, ValueError) as exc:
        return f"Error: {exc}"
