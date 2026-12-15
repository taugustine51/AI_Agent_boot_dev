"""Command-line entry point for the calculator coding agent."""

import argparse
import os
import sys

from functions.get_file_content import get_file_content
from functions.run_python import run_python_file
from functions.workspace import WORKSPACE
from prompts import system_prompt

MAX_ITERATIONS = 20
DEFAULT_MODEL = "gemini-2.5-flash"


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Ask Gemini about the bundled Python calculator. Read-only by default.",
        epilog='Example: python main.py "How does the calculator handle precedence?"',
    )
    request = parser.add_mutually_exclusive_group(required=True)
    request.add_argument("prompt", nargs="?", help="a quoted question or task")
    request.add_argument(
        "--demo", action="store_true", help="run the local calculator example offline"
    )
    parser.add_argument(
        "--allow-run", action="store_true", help="let Gemini run local Python scripts"
    )
    parser.add_argument(
        "--allow-write", action="store_true", help="let Gemini create or replace files"
    )
    parser.add_argument(
        "-v", "--verbose", action="store_true", help="show tool calls and token usage"
    )
    args = parser.parse_args(argv)
    if args.prompt is not None and not args.prompt.strip():
        parser.error("provide a non-empty prompt")
    return args


def demo():
    """Use two real tools with fixed inputs, without loading the SDK or API key."""
    print("Offline demo | calculator/")
    expression = get_file_content(WORKSPACE, "example.txt").strip()
    if expression.startswith("Error:") or not expression:
        raise RuntimeError(expression or "example.txt is empty")
    print(f"[1] Read example.txt: {expression}")
    print(f'[2] Run main.py "{expression}"')
    result = run_python_file(WORKSPACE, "main.py", [expression])
    if not result.startswith("STDOUT:"):
        raise RuntimeError(result)
    output = result.removeprefix("STDOUT:\n")
    if output.startswith("Error: "):
        raise RuntimeError(output.removeprefix("Error: "))
    print(output)


def run_agent(client, args):
    from google.genai import types

    from functions.call_function import TOOLS, available_functions, call_function

    allowed = available_functions(allow_run=args.allow_run, allow_write=args.allow_write)
    config = types.GenerateContentConfig(
        tools=[types.Tool(function_declarations=[TOOLS[fn] for fn in allowed.values()])],
        system_instruction=system_prompt,
    )
    messages = [types.Content(role="user", parts=[types.Part(text=args.prompt)])]
    model = os.getenv("GEMINI_MODEL") or DEFAULT_MODEL

    for turn in range(1, MAX_ITERATIONS + 1):
        response = client.models.generate_content(model=model, contents=messages, config=config)
        if args.verbose and response.usage_metadata:
            usage = response.usage_metadata
            print(
                f"Turn {turn} | prompt: {usage.prompt_token_count} tokens | "
                f"response: {usage.candidates_token_count} tokens",
                file=sys.stderr,
            )

        calls = response.function_calls
        if not calls:
            if not response.text:
                raise RuntimeError("Gemini returned no answer. Try a more specific question.")
            return response.text

        if not response.candidates or not response.candidates[0].content:
            raise RuntimeError("Gemini returned tool calls without a conversation turn.")
        messages.append(response.candidates[0].content)
        parts = [call_function(call, allowed, args.verbose) for call in calls]
        messages.append(types.Content(role="tool", parts=parts))

    raise RuntimeError(f"Stopped after {MAX_ITERATIONS} turns without a final answer.")


def main(argv=None):
    args = parse_args(argv)
    if args.demo:
        demo()
        return

    try:
        from dotenv import load_dotenv
        from google import genai
        from google.genai import errors
        from httpx import HTTPError
    except ImportError as exc:
        raise RuntimeError("Install the dependencies with 'uv sync' or run --demo.") from exc

    load_dotenv(WORKSPACE.parent / ".env")
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("Set GEMINI_API_KEY in .env or run --demo for a local example.")

    try:
        client = genai.Client(api_key=api_key)
        print(run_agent(client, args))
    except errors.APIError as exc:
        raise RuntimeError(
            f"Gemini request failed ({exc.code}). Check your API key, model and quota."
        ) from exc
    except HTTPError as exc:
        raise RuntimeError("Could not reach Gemini. Check your connection.") from exc


if __name__ == "__main__":
    try:
        main()
    except RuntimeError as exc:
        sys.exit(f"Error: {exc}")
