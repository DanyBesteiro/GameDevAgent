import tempfile
import unittest
from pathlib import Path

from gamedev_agent.domain.code_editor.entities.repository_context import (
    RepositoryContext,
)
from gamedev_agent.infrastructure.code_editor.planning.opencode_task_planner import (
    OpenCodeTaskPlanner,
    TaskPlanningError,
)


class FakeOpenCodeExecutor:
    def __init__(self, output: str) -> None:
        self.output = output
        self.last_prompt = None
        self.last_working_directory = None

    def execute(self, prompt: str, working_directory: Path) -> str:
        self.last_prompt = prompt
        self.last_working_directory = working_directory
        return self.output


class OpenCodeTaskPlannerTestCase(unittest.TestCase):
    def setUp(self):
        self.temp_directory = tempfile.TemporaryDirectory()
        self.project_root = Path(self.temp_directory.name)

        self.context = RepositoryContext(
            project_root=self.project_root,
            project_name="TestProject",
            summary="A test project.",
            languages=("Python",),
            frameworks=("FastAPI",),
            important_files=("README.md", "main.py"),
            conventions=("pyproject.toml",),
        )

        self.valid_output = """
        {
            "summary": "Implement a new API endpoint.",
            "steps": [
                {
                    "description": "Create the endpoint.",
                    "files": ["src/api/routes.py"]
                },
                {
                    "description": "Add endpoint tests.",
                    "files": ["tests/test_routes.py"]
                }
            ],
            "acceptance_criteria": [
                "The endpoint returns HTTP 200.",
                "Automated tests pass."
            ]
        }
        """

    def tearDown(self):
        self.temp_directory.cleanup()

    def test_creates_implementation_plan(self):
        executor = FakeOpenCodeExecutor(self.valid_output)
        planner = OpenCodeTaskPlanner(executor)

        plan = planner.create_plan(
            task="Create a new API endpoint.",
            context=self.context,
        )

        self.assertEqual(
            plan.summary,
            "Implement a new API endpoint.",
        )
        self.assertEqual(len(plan.steps), 2)
        self.assertEqual(
            plan.steps[0].files,
            ("src/api/routes.py",),
        )
        self.assertEqual(
            len(plan.acceptance_criteria),
            2,
        )

    def test_uses_repository_root_as_working_directory(self):
        executor = FakeOpenCodeExecutor(self.valid_output)
        planner = OpenCodeTaskPlanner(executor)

        planner.create_plan(
            task="Create a new API endpoint.",
            context=self.context,
        )

        self.assertEqual(
            executor.last_working_directory,
            self.project_root,
        )

    def test_includes_repository_context_in_prompt(self):
        executor = FakeOpenCodeExecutor(self.valid_output)
        planner = OpenCodeTaskPlanner(executor)

        planner.create_plan(
            task="Create a new API endpoint.",
            context=self.context,
        )

        self.assertIn("TestProject", executor.last_prompt)
        self.assertIn("FastAPI", executor.last_prompt)
        self.assertIn("Do not create", executor.last_prompt)

    def test_accepts_json_inside_markdown_output(self):
        output = f"""
        Here is the proposed plan:

        ```json
        {self.valid_output}
        ```
        """

        executor = FakeOpenCodeExecutor(output)
        planner = OpenCodeTaskPlanner(executor)

        plan = planner.create_plan(
            task="Create a new API endpoint.",
            context=self.context,
        )

        self.assertEqual(len(plan.steps), 2)

    def test_rejects_empty_task(self):
        executor = FakeOpenCodeExecutor(self.valid_output)
        planner = OpenCodeTaskPlanner(executor)

        with self.assertRaises(ValueError):
            planner.create_plan("", self.context)

        self.assertIsNone(executor.last_prompt)

    def test_rejects_invalid_json(self):
        executor = FakeOpenCodeExecutor("This is not valid JSON.")
        planner = OpenCodeTaskPlanner(executor)

        with self.assertRaises(TaskPlanningError):
            planner.create_plan(
                task="Create an endpoint.",
                context=self.context,
            )

    def test_rejects_plan_without_steps(self):
        executor = FakeOpenCodeExecutor("""
        {
            "summary": "An incomplete plan.",
            "steps": [],
            "acceptance_criteria": ["Tests pass."]
        }
        """)
        planner = OpenCodeTaskPlanner(executor)

        with self.assertRaises(TaskPlanningError):
            planner.create_plan(
                task="Create an endpoint.",
                context=self.context,
            )

    def test_rejects_plan_without_acceptance_criteria(self):
        executor = FakeOpenCodeExecutor("""
        {
            "summary": "An incomplete plan.",
            "steps": [
                {"description": "Implement endpoint.", "files": []}
            ],
            "acceptance_criteria": []
        }
        """)
        planner = OpenCodeTaskPlanner(executor)

        with self.assertRaises(TaskPlanningError):
            planner.create_plan(
                task="Create an endpoint.",
                context=self.context,
            )


if __name__ == "__main__":
    unittest.main()
