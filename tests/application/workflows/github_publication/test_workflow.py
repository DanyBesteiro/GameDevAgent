import tempfile
import unittest

from pathlib import Path
from unittest.mock import MagicMock

from gamedev_agent.application.workflows.github_publication.workflow import (
    GitHubPublicationWorkflow,
)


class GitHubPublicationWorkflowTestCase(unittest.TestCase):

    def setUp(self):
        self.temp_directory = tempfile.TemporaryDirectory()
        self.working_directory = Path(self.temp_directory.name)

        self.git_repository = MagicMock()
        self.executor = MagicMock()
        self.validation_runner = MagicMock()
        self.pull_request_provider = MagicMock()

        self.git_repository.is_repository.return_value = True
        self.git_repository.has_uncommitted_changes.return_value = False
        self.git_repository.get_current_branch.return_value = "main"
        self.git_repository.commit.return_value = "abc123"

        self.executor.execute.return_value = "Task completed"

        self.pull_request_provider.create_pull_request.return_value = (
            "https://github.com/user/repo/pull/1"
        )

        self.workflow = GitHubPublicationWorkflow(
            git_repository=self.git_repository,
            executor=self.executor,
            validation_runner=self.validation_runner,
            pull_request_provider=self.pull_request_provider,
        )

    def tearDown(self):
        self.temp_directory.cleanup()

    def execute_workflow(self):
        return self.workflow.execute(
            task="Implement a new feature.",
            working_directory=self.working_directory,
            base_branch="main",
            head_branch="feature/new-feature",
            pr_title="feat: implement new feature",
            pr_body="Implements a new feature.",
            validation_commands=[
                ["python", "-m", "unittest", "discover"]
            ],
        )

    def test_completes_publication_successfully(self):
        result = self.execute_workflow()

        self.assertEqual(result["status"], "completed")
        self.assertEqual(result["commit_hash"], "abc123")
        self.assertEqual(
            result["pull_request_url"],
            "https://github.com/user/repo/pull/1",
        )

        self.git_repository.create_branch.assert_called_once()
        self.executor.execute.assert_called_once()
        self.validation_runner.run.assert_called_once()
        self.git_repository.commit.assert_called_once()
        self.git_repository.push.assert_called_once()
        self.pull_request_provider.create_pull_request.assert_called_once()

    def test_stops_when_validations_fail(self):
        self.validation_runner.run.side_effect = RuntimeError(
            "Tests failed."
        )

        result = self.execute_workflow()

        self.assertEqual(result["status"], "failed")
        self.assertEqual(result["failed_at"], "run_validations")
        self.assertIn("Tests failed.", result["error"])

        self.git_repository.commit.assert_not_called()
        self.git_repository.push.assert_not_called()
        self.pull_request_provider.create_pull_request.assert_not_called()

    def test_stops_when_repository_has_uncommitted_changes(self):
        self.git_repository.has_uncommitted_changes.return_value = True

        result = self.execute_workflow()

        self.assertEqual(result["status"], "failed")
        self.assertEqual(result["failed_at"], "validate_repository")

        self.git_repository.create_branch.assert_not_called()
        self.executor.execute.assert_not_called()
        self.git_repository.commit.assert_not_called()
        self.git_repository.push.assert_not_called()
        self.pull_request_provider.create_pull_request.assert_not_called()

    def test_rejects_working_on_main_branch(self):
        result = self.workflow.execute(
            task="Implement a new feature.",
            working_directory=self.working_directory,
            base_branch="main",
            head_branch="main",
            pr_title="feat: implement new feature",
            pr_body="Description",
            validation_commands=[["python", "--version"]],
        )

        self.assertEqual(result["status"], "failed")
        self.assertEqual(result["failed_at"], "validate_repository")

        self.git_repository.create_branch.assert_not_called()
        self.executor.execute.assert_not_called()


if __name__ == "__main__":
    unittest.main()