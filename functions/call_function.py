"""Translate between Gemini's tool protocol and the four local Python functions."""

import sys

from google.genai import types

from functions.get_file_content import get_file_content
from functions.get_files_info import get_files_info
from functions.get_writing_file import write_file
from functions.run_python import run_python_file
from functions.workspace import WORKSPACE


def declaration(name, description, properties, required=()):
    return types.FunctionDeclaration(
        name=name,
        description=description,
        parameters=types.Schema(
            type=types.Type.OBJECT, properties=properties, required=list(required) or None
        ),
    )


FILE_PATH = types.Schema(type=types.Type.STRING, description="Relative file path")
TOOLS = {
    get_files_info: declaration(
        "get_files_info",
        "List file sizes and directory names.",
        {
            "directory": types.Schema(
                type=types.Type.STRING, description="Relative directory, default ."
            )
        },
    ),
    get_file_content: declaration(
        "get_file_content",
        "Read up to 10,000 characters from a UTF-8 file.",
        {"file_path": FILE_PATH},
        ["file_path"],
    ),
    write_file: declaration(
        "write_file",
        "Create or replace a UTF-8 file, including any missing parent directories.",
        {"file_path": FILE_PATH, "content": types.Schema(type=types.Type.STRING)},
        ["file_path", "content"],
    ),
    run_python_file: declaration(
        "run_python_file",
        "Run a Python script with optional command-line arguments.",
        {
            "file_path": FILE_PATH,
            "args": types.Schema(
                type=types.Type.ARRAY, items=types.Schema(type=types.Type.STRING)
            ),
        },
        ["file_path"],
    ),
}


def available_functions(*, allow_write=False, allow_run=False):
    functions = [get_files_info, get_file_content]
    if allow_write:
        functions.append(write_file)
    if allow_run:
        functions.append(run_python_file)
    return {TOOLS[fn].name: fn for fn in functions}


def call_function(call: types.FunctionCall, allowed: dict, verbose=False) -> types.Part:
    """Apply the same permissions to dispatch as to the tools advertised to Gemini."""
    name = call.name or "unknown"
    args = dict(call.args or {})
    if verbose:
        # Printing raw arguments would include the entire contents of writes.
        path = args.get("file_path", args.get("directory", "."))
        print(f"  {name}({path!r})", file=sys.stderr)

    if name not in allowed:
        response = {"error": f"Unknown or disabled tool: {name}"}
    else:
        try:
            result = allowed[name](WORKSPACE, **args)
            response = {"result": result}
        except TypeError:
            response = {"error": f"Invalid arguments for {name}"}

    return types.Part.from_function_response(name=name, response=response)
