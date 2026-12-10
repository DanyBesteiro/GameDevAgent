
import unittest
from pathlib import Path

from gamedev_agent.application.workflows.generic_task.workflow import (
    GenericTaskWorkflow,
)


class FakeOpenCodeExecutor:

    def execute(
        self,
        prompt: str,
        working_directory: Path,
    ) -> str:
        return f"Executed: {prompt}"


class TestGenericTaskWorkflow(unittest.TestCase):

    def setUp(self):
        self.executor = FakeOpenCodeExecutor()
        self.workflow = GenericTaskWorkflow(self.executor)

    def test_executes_task_successfully(self):

        result = self.workflow.execute(
            task="Analyze the game architecture",
            working_directory=Path("/workspace/GorillaZ"),
        )

        self.assertEqual(
            result["result"],
            "Executed: Analyze the game architecture",
        )

    def test_rejects_empty_task(self):

        with self.assertRaises(ValueError):
            self.workflow.execute(
                task=" ",
                working_directory=Path("/workspace"),
            )


if __name__ == "__main__":
    unittest.main()
