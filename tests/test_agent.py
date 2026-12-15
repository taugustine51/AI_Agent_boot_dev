"""Exercise the Gemini protocol with scripted responses. No requests are sent."""

import io
import unittest
from contextlib import redirect_stderr, redirect_stdout
from types import SimpleNamespace
from unittest.mock import Mock, patch

from google.genai import types

import main
from functions.call_function import available_functions, call_function


class AgentTests(unittest.TestCase):
    def test_demo_uses_local_tools(self):
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            main.main(["--demo"])
        self.assertIn("Offline demo", stdout.getvalue())
        self.assertIn('"result": 11', stdout.getvalue())

    def test_missing_key_fails_before_client_creation(self):
        with (
            patch("dotenv.load_dotenv"),
            patch.dict("os.environ", {"GEMINI_API_KEY": ""}),
            patch("google.genai.Client") as client,
            self.assertRaisesRegex(RuntimeError, "GEMINI_API_KEY"),
        ):
            main.main(["Explain the code."])
        client.assert_not_called()

    def test_permissions_are_independent(self):
        read_only = {"get_files_info", "get_file_content"}
        self.assertEqual(set(available_functions()), read_only)
        enabled = available_functions(allow_run=True)
        self.assertEqual(set(enabled), read_only | {"run_python_file"})
        self.assertEqual(set(available_functions(allow_write=True)), read_only | {"write_file"})

    def test_unknown_disabled_and_incomplete_calls(self):
        for name in ("unknown", "write_file", "run_python_file", "get_file_content"):
            with self.subTest(name=name):
                call = types.FunctionCall(name=name, args={})
                part = call_function(call, available_functions())
                self.assertIn("error", part.function_response.response)

    def test_multiple_tool_results_are_returned_together(self):
        calls = [
            types.FunctionCall(name="get_file_content", args={"file_path": "example.txt"}),
            types.FunctionCall(name="get_files_info", args={"directory": "pkg"}),
        ]
        request = types.Content(
            role="model", parts=[types.Part(function_call=call) for call in calls]
        )
        answer = types.Content(role="model", parts=[types.Part(text="Example found.")])
        client = Mock()
        client.models.generate_content.side_effect = [
            types.GenerateContentResponse(candidates=[types.Candidate(content=request)]),
            types.GenerateContentResponse(candidates=[types.Candidate(content=answer)]),
        ]
        args = main.parse_args(["Find the example."])
        self.assertEqual(main.run_agent(client, args), "Example found.")
        kwargs = client.models.generate_content.call_args.kwargs
        declarations = kwargs["config"].tools[0].function_declarations
        self.assertEqual({fn.name for fn in declarations}, set(available_functions()))
        history = kwargs["contents"]
        self.assertEqual([turn.role for turn in history], ["user", "model", "tool"])
        results = [part.function_response.response["result"] for part in history[-1].parts]
        self.assertEqual(results[0].strip(), "3 + 4 * 2")
        self.assertIn("calculator.py", results[1])

    def test_verbose_prints_one_answer_and_counts_to_stderr(self):
        client = Mock()
        client.models.generate_content.return_value = SimpleNamespace(
            function_calls=[],
            text="Final answer",
            usage_metadata=SimpleNamespace(prompt_token_count=25, candidates_token_count=3),
        )
        stdout, stderr = io.StringIO(), io.StringIO()
        with (
            patch("dotenv.load_dotenv"),
            patch.dict("os.environ", {"GEMINI_API_KEY": "test"}),
            patch("google.genai.Client", return_value=client),
            redirect_stdout(stdout),
            redirect_stderr(stderr),
        ):
            main.main(["--verbose", "Explain the calculation."])
        self.assertEqual(stdout.getvalue(), "Final answer\n")
        self.assertIn("prompt: 25 tokens | response: 3 tokens", stderr.getvalue())

    def test_turn_limit(self):
        client = Mock()
        client.models.generate_content.return_value = SimpleNamespace(
            function_calls=[types.FunctionCall(name="get_files_info", args={})],
            candidates=[types.Candidate(content=types.Content(role="model"))],
        )
        with patch.object(main, "MAX_ITERATIONS", 2):
            with self.assertRaisesRegex(RuntimeError, "Stopped after 2 turns"):
                main.run_agent(client, main.parse_args(["List files."]))
        self.assertEqual(client.models.generate_content.call_count, 2)
