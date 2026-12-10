
import subprocess
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from gamedev_agent.infrastructure.github.github_pull_request_adapter import (
    GitHubAuthenticationError,
    GitHubCliNotFoundError,
    GitHubPullRequestAdapter,
    GitHubPullRequestError,
)


class GitHubPullRequestAdapterTestCase(unittest.TestCase):

    def setUp(self) -> None:
        self.adapter = GitHubPullRequestAdapter()
        self.working_directory = Path("/tmp")
        self.executable_path = "/usr/bin/gh"

    @patch(
        "gamedev_agent.infrastructure.github.github_pull_request_adapter.shutil.which"
    )
    def test_raises_when_github_cli_is_missing(
        self,
        mock_which: MagicMock,
    ) -> None:
        mock_which.return_value = None

        with self.assertRaises(GitHubCliNotFoundError):
            self.adapter.find_pull_request(
                self.working_directory,
                "feature/test",
                "main",
            )

    def test_find_pull_request_returns_existing_url(self) -> None:
        expected_url = "https://github.com/example/repo/pull/1"

        with patch.object(
            self.adapter,
            "_run",
            return_value=expected_url,
        ):
            result = self.adapter.find_pull_request(
                self.working_directory,
                "feature/test",
                "main",
            )

        self.assertEqual(expected_url, result)

    def test_find_pull_request_returns_none_when_not_found(self) -> None:
        with patch.object(
            self.adapter,
            "_run",
            return_value="",
        ):
            result = self.adapter.find_pull_request(
                self.working_directory,
                "feature/test",
                "main",
            )

        self.assertIsNone(result)

    def test_find_pull_request_rejects_empty_head_branch(self) -> None:
        with self.assertRaises(ValueError):
            self.adapter.find_pull_request(
                self.working_directory,
                "",
                "main",
            )

    def test_find_pull_request_rejects_empty_base_branch(self) -> None:
        with self.assertRaises(ValueError):
            self.adapter.find_pull_request(
                self.working_directory,
                "feature/test",
                "",
            )

    def test_create_pull_request_returns_existing_url(self) -> None:
        expected_url = "https://github.com/example/repo/pull/1"

        with patch.object(
            self.adapter,
            "find_pull_request",
            return_value=expected_url,
        ) as mock_find:
            with patch.object(self.adapter, "_run") as mock_run:
                result = self.adapter.create_pull_request(
                    self.working_directory,
                    "Test PR",
                    "Test description",
                    "feature/test",
                    "main",
                )

        self.assertEqual(expected_url, result)
        mock_find.assert_called_once()
        mock_run.assert_not_called()

    def test_create_pull_request_creates_new_pull_request(self) -> None:
        expected_url = "https://github.com/example/repo/pull/2"

        with patch.object(
            self.adapter,
            "find_pull_request",
            return_value=None,
        ):
            with patch.object(
                self.adapter,
                "_run",
                return_value=expected_url,
            ) as mock_run:
                result = self.adapter.create_pull_request(
                    self.working_directory,
                    "Test PR",
                    "Test description",
                    "feature/test",
                    "main",
                )

        self.assertEqual(expected_url, result)

        mock_run.assert_called_once_with(
            self.working_directory,
            "pr",
            "create",
            "--title",
            "Test PR",
            "--body",
            "Test description",
            "--head",
            "feature/test",
            "--base",
            "main",
        )

    def test_create_pull_request_rejects_empty_title(self) -> None:
        with self.assertRaises(ValueError):
            self.adapter.create_pull_request(
                self.working_directory,
                "",
                "Test description",
                "feature/test",
                "main",
            )

    def test_create_pull_request_rejects_empty_head_branch(self) -> None:
        with self.assertRaises(ValueError):
            self.adapter.create_pull_request(
                self.working_directory,
                "Test PR",
                "Test description",
                "",
                "main",
            )

    def test_create_pull_request_rejects_empty_base_branch(self) -> None:
        with self.assertRaises(ValueError):
            self.adapter.create_pull_request(
                self.working_directory,
                "Test PR",
                "Test description",
                "feature/test",
                "",
            )

    @patch(
        "gamedev_agent.infrastructure.github.github_pull_request_adapter.subprocess.run"
    )
    @patch(
        "gamedev_agent.infrastructure.github.github_pull_request_adapter.shutil.which"
    )
    def test_run_raises_authentication_error(
        self,
        mock_which: MagicMock,
        mock_run: MagicMock,
    ) -> None:
        mock_which.return_value = self.executable_path

        mock_run.side_effect = subprocess.CalledProcessError(
            returncode=1,
            cmd=["gh"],
            stderr="You are not logged in. Run gh auth login.",
        )

        with self.assertRaises(GitHubAuthenticationError):
            self.adapter._run(
                self.working_directory,
                "pr",
                "list",
            )

    @patch(
        "gamedev_agent.infrastructure.github.github_pull_request_adapter.subprocess.run"
    )
    @patch(
        "gamedev_agent.infrastructure.github.github_pull_request_adapter.shutil.which"
    )
    def test_run_raises_generic_error(
        self,
        mock_which: MagicMock,
        mock_run: MagicMock,
    ) -> None:
        mock_which.return_value = self.executable_path

        mock_run.side_effect = subprocess.CalledProcessError(
            returncode=1,
            cmd=["gh"],
            stderr="Repository not found.",
        )

        with self.assertRaises(GitHubPullRequestError):
            self.adapter._run(
                self.working_directory,
                "pr",
                "list",
            )

    @patch(
        "gamedev_agent.infrastructure.github.github_pull_request_adapter.subprocess.run"
    )
    @patch(
        "gamedev_agent.infrastructure.github.github_pull_request_adapter.shutil.which"
    )
    def test_run_raises_timeout_error(
        self,
        mock_which: MagicMock,
        mock_run: MagicMock,
    ) -> None:
        mock_which.return_value = self.executable_path

        mock_run.side_effect = subprocess.TimeoutExpired(
            cmd=["gh"],
            timeout=60,
        )

        with self.assertRaises(GitHubPullRequestError):
            self.adapter._run(
                self.working_directory,
                "pr",
                "list",
            )


if __name__ == "__main__":
    unittest.main()
