
import subprocess
import unittest
from pathlib import Path
from unittest.mock import patch, Mock

from gamedev_agent.infrastructure.opencode.opencode_client import (
    OpenCodeClient,
    OpenCodeNotFoundError,
    OpenCodeExecutionError,
)


class TestOpenCodeClient(unittest.TestCase):

    def setUp(self):
        self.client = OpenCodeClient()

    @patch("gamedev_agent.infrastructure.opencode.opencode_client.shutil.which")
    @patch("gamedev_agent.infrastructure.opencode.opencode_client.subprocess.run")
    def test_get_version_returns_version(
        self,
        mock_run,
        mock_which,
    ):
        mock_which.return_value = "/usr/bin/opencode"

        mock_run.return_value = Mock(
            stdout="opencode v2.4.5\n"
        )

        version = self.client.get_version()

        self.assertEqual(version, "opencode v2.4.5")

    @patch("gamedev_agent.infrastructure.opencode.opencode_client.shutil.which")
    def test_get_version_raises_when_opencode_is_missing(
        self,
        mock_which,
    ):
        mock_which.return_value = None

        with self.assertRaises(OpenCodeNotFoundError):
            self.client.get_version()

    @patch("gamedev_agent.infrastructure.opencode.opencode_client.shutil.which")
    @patch("gamedev_agent.infrastructure.opencode.opencode_client.subprocess.run")
    def test_execute_returns_output(
        self,
        mock_run,
        mock_which,
    ):
        mock_which.return_value = "/usr/bin/opencode"
        mock_run.return_value = Mock(
            stdout="Task completed successfully"
        )

        with patch.object(Path, "is_dir", return_value=True):
            result = self.client.execute(
                prompt="Analyze this project",
                working_directory=Path("/workspace/GorillaZ"),
            )

        self.assertEqual(result, "Task completed successfully")

        mock_run.assert_called_once()

    def test_execute_rejects_empty_prompt(self):
        with self.assertRaises(ValueError):
            self.client.execute(
                prompt=" ",
                working_directory=Path("/workspace/GorillaZ"),
            )

    @patch("gamedev_agent.infrastructure.opencode.opencode_client.shutil.which")
    def test_execute_rejects_invalid_directory(
        self,
        mock_which,
    ):
        mock_which.return_value = "/usr/bin/opencode"

        with patch.object(Path, "is_dir", return_value=False):
            with self.assertRaises(ValueError):
                self.client.execute(
                    prompt="Analyze project",
                    working_directory=Path("/invalid"),
                )

    @patch("gamedev_agent.infrastructure.opencode.opencode_client.shutil.which")
    @patch("gamedev_agent.infrastructure.opencode.opencode_client.subprocess.run")
    def test_execute_raises_when_process_fails(
        self,
        mock_run,
        mock_which,
    ):
        mock_which.return_value = "/usr/bin/opencode"

        mock_run.side_effect = subprocess.CalledProcessError(
            returncode=1,
            cmd=["opencode", "run"],
            stderr="Execution failed",
        )

        with patch.object(Path, "is_dir", return_value=True):
            with self.assertRaises(OpenCodeExecutionError):
                self.client.execute(
                    prompt="Analyze project",
                    working_directory=Path("/workspace/GorillaZ"),
                )


if __name__ == "__main__":
    unittest.main()
