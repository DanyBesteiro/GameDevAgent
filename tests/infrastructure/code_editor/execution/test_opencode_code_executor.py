
import tempfile
import unittest
from pathlib import Path

from gamedev_agent.domain.code_editor.entities.implementation_plan import (
    ImplementationPlan,
    ImplementationStep,
)
from gamedev_agent.infrastructure.code_editor.execution.opencode_code_executor import (
    CodeExecutionError,
    OpenCodeCodeExecutor,
)


class FakeOpenCodeExecutor:

    def __init__(self, output: str) -> None:
        self.output = output
        self.prompt = None
        self.working_directory = None

    def execute(self, prompt: str, working_directory: Path) -> str:
        self.prompt = prompt
        self.working_directory = working_directory
        return self.output


class FailingOpenCodeExecutor:

    def execute(self, prompt: str, working_directory: Path) -> str:
        raise RuntimeError("OpenCode unavailable")


class OpenCodeCodeExecutorTestCase(unittest.TestCase):

    def setUp(self) -> None:
        self.temp_directory = tempfile.TemporaryDirectory()
        self.project_root = Path(self.temp_directory.name)

        self.plan = ImplementationPlan(
            summary="Implement a new game feature.",
            steps=(
                ImplementationStep(
                    description="Implement the game feature.",
                    files=("src/game.js",),
                ),
            ),
            acceptance_criteria=(
                "The game feature works correctly.",
            ),
        )

        self.output = """
{
    "summary": "Game feature implemented.",
    "changed_files": ["src/game.js"],
    "warnings": []
}
"""

    def tearDown(self) -> None:
        self.temp_directory.cleanup()

    def test_implements_plan_successfully(self) -> None:
        executor = FakeOpenCodeExecutor(self.output)
        code_executor = OpenCodeCodeExecutor(executor)

        result = code_executor.implement(
            self.plan,
            self.project_root,
        )

        self.assertEqual(
            result.summary,
            "Game feature implemented.",
        )
        self.assertEqual(
            result.changed_files,
            ("src/game.js",),
        )
        self.assertEqual(result.warnings, ())
        self.assertEqual(result.output, self.output)

    def test_uses_repository_root_as_working_directory(self) -> None:
        executor = FakeOpenCodeExecutor(self.output)
        code_executor = OpenCodeCodeExecutor(executor)

        code_executor.implement(self.plan, self.project_root)

        self.assertEqual(
            executor.working_directory,
            self.project_root,
        )

    def test_includes_plan_in_prompt(self) -> None:
        executor = FakeOpenCodeExecutor(self.output)
        code_executor = OpenCodeCodeExecutor(executor)

        code_executor.implement(self.plan, self.project_root)

        self.assertIn("Implement the game feature.", executor.prompt)
        self.assertIn("The game feature works correctly.", executor.prompt)
        self.assertIn("src/game.js", executor.prompt)

    def test_rejects_invalid_working_directory(self) -> None:
        executor = FakeOpenCodeExecutor(self.output)
        code_executor = OpenCodeCodeExecutor(executor)

        invalid_directory = self.project_root / "missing"

        with self.assertRaises(ValueError):
            code_executor.implement(self.plan, invalid_directory)

    def test_rejects_absolute_paths(self) -> None:
        plan = ImplementationPlan(
            summary="Unsafe plan.",
            steps=(
                ImplementationStep(
                    description="Modify an external file.",
                    files=("/tmp/external.py",),
                ),
            ),
            acceptance_criteria=("File is modified.",),
        )

        executor = FakeOpenCodeExecutor(self.output)
        code_executor = OpenCodeCodeExecutor(executor)

        with self.assertRaises(ValueError):
            code_executor.implement(plan, self.project_root)

    def test_rejects_parent_directory_paths(self) -> None:
        plan = ImplementationPlan(
            summary="Unsafe plan.",
            steps=(
                ImplementationStep(
                    description="Modify an external file.",
                    files=("../../external.py",),
                ),
            ),
            acceptance_criteria=("File is modified.",),
        )

        executor = FakeOpenCodeExecutor(self.output)
        code_executor = OpenCodeCodeExecutor(executor)

        with self.assertRaises(ValueError):
            code_executor.implement(plan, self.project_root)

    def test_wraps_opencode_execution_errors(self) -> None:
        code_executor = OpenCodeCodeExecutor(
            FailingOpenCodeExecutor()
        )

        with self.assertRaises(CodeExecutionError):
            code_executor.implement(self.plan, self.project_root)

    def test_rejects_empty_output(self) -> None:
        executor = FakeOpenCodeExecutor("")
        code_executor = OpenCodeCodeExecutor(executor)

        with self.assertRaises(CodeExecutionError):
            code_executor.implement(self.plan, self.project_root)

    def test_rejects_invalid_json(self) -> None:
        executor = FakeOpenCodeExecutor("Invalid response")
        code_executor = OpenCodeCodeExecutor(executor)

        with self.assertRaises(CodeExecutionError):
            code_executor.implement(self.plan, self.project_root)

    def test_rejects_invalid_summary(self) -> None:
        executor = FakeOpenCodeExecutor(
            '{"summary": "", "changed_files": [], "warnings": []}'
        )
        code_executor = OpenCodeCodeExecutor(executor)

        with self.assertRaises(CodeExecutionError):
            code_executor.implement(self.plan, self.project_root)

    def test_rejects_invalid_changed_files(self) -> None:
        executor = FakeOpenCodeExecutor(
            '{"summary": "Done", "changed_files": "game.js", "warnings": []}'
        )
        code_executor = OpenCodeCodeExecutor(executor)

        with self.assertRaises(CodeExecutionError):
            code_executor.implement(self.plan, self.project_root)

    def test_rejects_invalid_warnings(self) -> None:
        executor = FakeOpenCodeExecutor(
            '{"summary": "Done", "changed_files": [], "warnings": "none"}'
        )
        code_executor = OpenCodeCodeExecutor(executor)

        with self.assertRaises(CodeExecutionError):
            code_executor.implement(self.plan, self.project_root)


if __name__ == "__main__":
    unittest.main()
