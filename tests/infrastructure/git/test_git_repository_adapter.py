
import subprocess
import tempfile
import unittest

from pathlib import Path

from gamedev_agent.infrastructure.git.git_repository_adapter import (
    GitRepositoryError,
    GitRepositoryAdapter,
)


class GitRepositoryAdapterTestCase(unittest.TestCase):

    def setUp(self) -> None:
        self.temp_directory = tempfile.TemporaryDirectory()
        self.repository_path = Path(self.temp_directory.name)

        self.adapter = GitRepositoryAdapter()

        self._initialize_repository()

    def tearDown(self) -> None:
        self.temp_directory.cleanup()

    def _run_git(self, *arguments: str) -> str:
        result = subprocess.run(
            ["git", *arguments],
            cwd=self.repository_path,
            capture_output=True,
            text=True,
            check=True,
        )
        return result.stdout.strip()

    def _initialize_repository(self) -> None:
        self._run_git("init")
        self._run_git("config", "user.name", "GameDevAgent Tests")
        self._run_git("config", "user.email", "tests@gamedevagent.local")

        (self.repository_path / "README.md").write_text(
            "# Test repository\n",
            encoding="utf-8",
        )

        self._run_git("add", "README.md")
        self._run_git("commit", "-m", "Initial commit")

    def test_is_repository_returns_true(self) -> None:
        self.assertTrue(
            self.adapter.is_repository(self.repository_path)
        )

    def test_is_repository_returns_false_for_invalid_directory(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            self.assertFalse(
                self.adapter.is_repository(Path(directory))
            )

    def test_get_current_branch_returns_branch_name(self) -> None:
        branch = self.adapter.get_current_branch(
            self.repository_path
        )

        self.assertTrue(branch.startswith(""))

        self.assertEqual(
            branch,
            self._run_git("branch", "--show-current"),
        )

    def test_has_uncommitted_changes_returns_false(self) -> None:
        self.assertFalse(
            self.adapter.has_uncommitted_changes(
                self.repository_path
            )
        )

    def test_has_uncommitted_changes_returns_true(self) -> None:
        file_path = self.repository_path / "new_file.txt"
        file_path.write_text("New content", encoding="utf-8")

        self.assertTrue(
            self.adapter.has_uncommitted_changes(
                self.repository_path
            )
        )

    def test_create_branch_creates_and_switches_branch(self) -> None:
        branch_name = "feature/test-branch"

        self.adapter.create_branch(
            self.repository_path,
            branch_name,
        )

        self.assertEqual(
            self.adapter.get_current_branch(self.repository_path),
            branch_name,
        )

    def test_create_branch_rejects_uncommitted_changes(self) -> None:
        file_path = self.repository_path / "new_file.txt"
        file_path.write_text("Uncommitted content", encoding="utf-8")

        with self.assertRaises(GitRepositoryError):
            self.adapter.create_branch(
                self.repository_path,
                "feature/invalid-branch",
            )

    def test_create_branch_rejects_empty_name(self) -> None:
        with self.assertRaises(ValueError):
            self.adapter.create_branch(
                self.repository_path,
                "",
            )

    def test_commit_creates_commit_and_returns_hash(self) -> None:
        file_path = self.repository_path / "feature.txt"
        file_path.write_text("Feature implementation", encoding="utf-8")

        commit_hash = self.adapter.commit(
            self.repository_path,
            "Implement feature",
        )

        self.assertEqual(
            commit_hash,
            self._run_git("rev-parse", "HEAD"),
        )

        self.assertEqual(len(commit_hash), 40)

        self.assertFalse(
            self.adapter.has_uncommitted_changes(
                self.repository_path
            )
        )

    def test_commit_rejects_empty_message(self) -> None:
        with self.assertRaises(ValueError):
            self.adapter.commit(
                self.repository_path,
                "",
            )

    def test_commit_rejects_when_no_changes_exist(self) -> None:
        with self.assertRaises(GitRepositoryError):
            self.adapter.commit(
                self.repository_path,
                "Empty commit",
            )

    def test_push_publishes_branch(self) -> None:
        # Prepare a local bare remote repository.
        with tempfile.TemporaryDirectory() as remote_directory:
            remote_path = Path(remote_directory)

            subprocess.run(
                ["git", "init", "--bare", str(remote_path)],
                check=True,
                capture_output=True,
                text=True,
            )

            self._run_git(
                "remote",
                "add",
                "origin",
                str(remote_path),
            )

            branch_name = "feature/push-test"

            self.adapter.create_branch(
                self.repository_path,
                branch_name,
            )

            self.adapter.push(
                self.repository_path,
                branch_name,
            )

            result = subprocess.run(
                ["git", "branch", "--list", branch_name],
                cwd=remote_path,
                capture_output=True,
                text=True,
                check=True,
            )

            self.assertIn(branch_name, result.stdout)


if __name__ == "__main__":
    unittest.main()
