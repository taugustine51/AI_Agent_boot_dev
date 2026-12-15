# Gemini coding agent

Ask Gemini why a Python calculator returns `11` for `3 + 4 * 2`. The agent can inspect the source, explain the evaluation order, and, with permission, edit files and run tests.

I built this command-line agent as a guided [Boot.dev](https://www.boot.dev/) project to learn how function calling connects a language model to local Python tools.

## Try it offline

With **Python 3.13+** installed, run the following from the repository root. The demo uses two local tools in a fixed order. It needs no API key or third-party packages.

```console
$ python main.py --demo
Offline demo | calculator/
[1] Read example.txt: 3 + 4 * 2
[2] Run main.py "3 + 4 * 2"
{
  "expression": "3 + 4 * 2",
  "result": 11
}
```

The demo reads [example.txt](calculator/example.txt) and runs the [calculator](calculator/main.py). Its [evaluator](calculator/pkg/calculator.py) keeps numbers and operators on separate stacks. It multiplies `4 * 2` before adding `3`.

## Ask Gemini

1. Install the locked dependencies with [uv](https://docs.astral.sh/uv/) by running `uv sync --locked`.
2. Copy [`.env.example`](.env.example) to `.env` in the repository root. Set `GEMINI_API_KEY` there or in your shell. The default model is `gemini-2.5-flash`. Set `GEMINI_MODEL` to use another Gemini model that supports function calling.
3. Start with a read-only question. Add `--verbose` to see tool names, paths, and per-turn token counts on standard error.

```sh
uv run python main.py "Show me where multiplication takes priority over addition." --verbose
```

| Task | Enabled tools | Example |
| --- | --- | --- |
| Inspect | List directories and read files | `"Explain how tests.py checks division."` |
| Test | Add `--allow-run` to execute Python | `"Run tests.py and summarize the results."` |
| Edit | Add `--allow-write` to create or replace files | `"Add a test for the example in example.txt."` |

To make and test a change in one session, combine both flags. Review the resulting edits before keeping them.

```sh
uv run python main.py --allow-write --allow-run "Add a test for 3 + 4 * 2 and run tests.py."
git diff -- calculator
```

> **Use a trusted checkout.** A live session sends the prompt and tool results, including any requested code, to Gemini. File tools resolve paths under `calculator/`. A Python script started by `--allow-run` has your operating system permissions and can access files outside that directory. Keep secrets out of the sample project.

## How the agent works

```mermaid
sequenceDiagram
    participant CLI as Python CLI
    participant Model as Gemini
    participant Tools as Local tools
    CLI->>Model: Question and enabled tools
    loop While Gemini requests tools
        Model-->>CLI: Tool names and arguments
        CLI->>Tools: Check permissions and dispatch
        Tools-->>CLI: Results or errors
        CLI->>Model: All results for this turn
    end
    Model-->>CLI: Final answer
```

[The CLI](main.py) sends the conversation and [system prompt](prompts.py) to Gemini. [The dispatcher](functions/call_function.py) checks each request against the enabled tools and supplies the [workspace path](functions/workspace.py). The loop stops after 20 turns. File reads stop at 10,000 characters and Python runs time out after 30 seconds.

## Run the tests

```sh
uv run python -m unittest discover -s tests -v
uv run python calculator/tests.py
```

The [agent tests](tests/test_agent.py) use scripted Gemini responses to exercise the conversation loop without network requests. The [tool tests](tests/test_tools.py) use temporary directories for file operations. The [calculator tests](calculator/tests.py) cover arithmetic, precedence, and invalid input.
