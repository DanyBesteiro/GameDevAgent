
import shutil
import subprocess
from pathlib import Path


class GitRepositoryError(Exception):
    """Base exception for Git repository operations."""


class GitNotFoundError(GitRepositoryError):
    """Raised when Git is not installed."""


class GitCommandError(GitRepositoryError):
    """Raised when a Git command fails."""


class GitRepositoryAdapter:

    def __init__(
        self,
        executable: str = "git",
        timeout: int = 60,
        remote: str = "origin",
    ) -> None:
        self.executable = executable
        self.timeout = timeout
        self.remote = remote

    def _get_executable(self) -> str:
        executable_path = shutil.which(self.executable)

        if executable_path is None:
            raise GitNotFoundError(
                f"Git executable not found: {self.executable}"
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
            raise GitCommandError(
                f"Git command timed out: {' '.join(arguments)}"
            ) from error

        except subprocess.CalledProcessError as error:
            message = error.stderr.strip() or error.stdout.strip()

            raise GitCommandError(
                f"Git command failed: {message}"
            ) from error

    def is_repository(
        self,
        working_directory: Path,
    ) -> bool:
        try:
            self._run(
                working_directory,
                "rev-parse",
                "--is-inside-work-tree",
            )
            return True

        except GitCommandError:
            return False

    def get_current_branch(
        self,
        working_directory: Path,
    ) -> str:
        branch = self._run(
            working_directory,
            "branch",
            "--show-current",
        )

        if not branch:
            raise GitRepositoryError(
                "Repository is in detached HEAD state."
            )

        return branch

    def has_uncommitted_changes(
        self,
        working_directory: Path,
    ) -> bool:
        status = self._run(
            working_directory,
            "status",
            "--porcelain",
        )

        return bool(status)

    def create_branch(
        self,
        working_directory: Path,
        branch_name: str,
    ) -> None:
        if not branch_name.strip():
            raise ValueError("Branch name cannot be empty.")

        if self.has_uncommitted_changes(working_directory):
            raise GitRepositoryError(
                "Cannot create a branch with uncommitted changes."
            )

        self._run(
            working_directory,
            "check-ref-format",
            "--branch",
            branch_name,
        )

        self._run(
            working_directory,
            "switch",
            "-c",
            branch_name,
        )

    def commit(
        self,
        working_directory: Path,
        message: str,
    ) -> str:
        if not message.strip():
            raise ValueError("Commit message cannot be empty.")

        if not self.has_uncommitted_changes(working_directory):
            raise GitRepositoryError(
                "There are no changes to commit."
            )

        self._run(
            working_directory,
            "add",
            "-A",
        )

        self._run(
            working_directory,
            "commit",
            "-m",
            message,
        )

        return self._run(
            working_directory,
            "rev-parse",
            "HEAD",
        )

    def push(
        self,
        working_directory: Path,
        branch_name: str,
    ) -> None:
        if not branch_name.strip():
            raise ValueError("Branch name cannot be empty.")

        self._run(
            working_directory,
            "push",
            "--set-upstream",
            self.remote,
            branch_name,
        )
