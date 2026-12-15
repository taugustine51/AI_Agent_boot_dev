# Calculator

The sample project for the [coding agent](../README.md). Enter a space-separated expression with `+`, `-`, `*`, or `/`. The [evaluator](pkg/calculator.py) handles multiplication and division before addition and subtraction. [The renderer](pkg/render.py) formats the result as JSON.

From the repository root, run the calculator or its tests directly.

```sh
python calculator/main.py "3 + 4 * 2"
python calculator/tests.py
```

The agent’s offline demo reads [example.txt](example.txt) as input. Change that file to try another expression.
