import shutil
import subprocess
from pathlib import Path


class GitHubPullRequestError(Exception):
    """Base exception for GitHub Pull Request operations."""


class GitHubCliNotFoundError(GitHubPullRequestError):
    """Raised when GitHub CLI is not installed."""


class GitHubAuthenticationError(GitHubPullRequestError):
    """Raised when GitHub authentication fails."""


class GitHubPullRequestAdapter:
    """GitHub Pull Request adapter using GitHub CLI."""

    def __init__(
        self,
        executable: str = "gh",
        timeout: int = 60,
    ) -> None:
        self.executable = executable
        self.timeout = timeout

    def _get_executable(self) -> str:
        executable_path = shutil.which(self.executable)

        if executable_path is None:
            raise GitHubCliNotFoundError(
                "GitHub CLI (gh) is not installed or is not available in PATH."
            )

        return executable_path

    def _run(
        self,
        working_directory: Path,
        *arguments: str,
    ) -> str:
        if not working_directory.is_dir():
            raise ValueError(
                f"Working directory does not exist: {working_directory}"
            )

        executable_path = self._get_executable()

        try:
            result = subprocess.run(
                [executable_path, *arguments],
                cwd=working_directory,
                capture_output=True,
                text=True,
                timeout=self.timeout,
                check=True,
            )

            return result.stdout.strip()

        except subprocess.TimeoutExpired as error:
            raise GitHubPullRequestError(
                "GitHub CLI operation timed out."
            ) from error

        except subprocess.CalledProcessError as error:
            message = error.stderr.strip() or error.stdout.strip()
            normalized_message = message.lower()

            authentication_errors = (
                "authentication",
                "not logged in",
                "gh auth login",
                "bad credentials",
            )

            if any(
                phrase in normalized_message
                for phrase in authentication_errors
            ):
                raise GitHubAuthenticationError(
                    "GitHub authentication failed. Check your GH_TOKEN."
                ) from error

            raise GitHubPullRequestError(
                f"GitHub CLI operation failed: {message}"
            ) from error

    def find_pull_request(
        self,
        working_directory: Path,
        head_branch: str,
        base_branch: str,
    ) -> str | None:
        if not head_branch.strip():
            raise ValueError("Head branch cannot be empty.")

        if not base_branch.strip():
            raise ValueError("Base branch cannot be empty.")

        result = self._run(
            working_directory,
            "pr",
            "list",
            "--state",
            "open",
            "--head",
            head_branch,
            "--base",
            base_branch,
            "--json",
            "url",
            "--jq",
            ".[0].url // empty",
        )

        return result or None

    def create_pull_request(
        self,
        working_directory: Path,
        title: str,
        body: str,
        head_branch: str,
        base_branch: str,
    ) -> str:
        if not title.strip():
            raise ValueError("Pull Request title cannot be empty.")

        if not head_branch.strip():
            raise ValueError("Head branch cannot be empty.")

        if not base_branch.strip():
            raise ValueError("Base branch cannot be empty.")

        existing_url = self.find_pull_request(
            working_directory=working_directory,
            head_branch=head_branch,
            base_branch=base_branch,
        )

        if existing_url is not None:
            return existing_url

        result = self._run(
            working_directory,
            "pr",
            "create",
            "--title",
            title,
            "--body",
            body,
            "--head",
            head_branch,
            "--base",
            base_branch,
        )

        if not result:
            raise GitHubPullRequestError(
                "GitHub did not return the Pull Request URL."
            )

        return result
