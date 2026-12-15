import tempfile
from unittest.mock import MagicMock, patch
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


class OpenCodeClientAgentTestCase(unittest.TestCase):

    def setUp(self):
        self.temp_directory = tempfile.TemporaryDirectory()
        self.working_directory = Path(self.temp_directory.name)

    def tearDown(self):
        self.temp_directory.cleanup()

    @patch(
        "gamedev_agent.infrastructure.opencode.opencode_client.shutil.which",
        return_value="/usr/bin/opencode",
    )
    @patch("gamedev_agent.infrastructure.opencode.opencode_client.subprocess.run")
    def test_execute_uses_configured_agent(self, run, which):
        client = OpenCodeClient(agent="plan")
        run.return_value = MagicMock(stdout="Plan generated", stderr="")

        result = client.execute(
            prompt="Create an implementation plan.",
            working_directory=self.working_directory,
        )

        command = run.call_args.args[0]

        self.assertEqual(result, "Plan generated")
        self.assertIn("--agent", command)
        self.assertEqual(command[command.index("--agent") + 1], "plan")
        self.assertEqual(command[-1], "Create an implementation plan.")

    @patch(
        "gamedev_agent.infrastructure.opencode.opencode_client.shutil.which",
        return_value="/usr/bin/opencode",
    )
    @patch("gamedev_agent.infrastructure.opencode.opencode_client.subprocess.run")
    def test_execute_uses_build_agent(self, run, which):
        client = OpenCodeClient(agent="build")
        run.return_value = MagicMock(stdout="Implementation completed", stderr="")

        client.execute(
            prompt="Implement the feature.",
            working_directory=self.working_directory,
        )

        command = run.call_args.args[0]

        self.assertIn("--agent", command)
        self.assertEqual(command[command.index("--agent") + 1], "build")

    @patch(
        "gamedev_agent.infrastructure.opencode.opencode_client.shutil.which",
        return_value="/usr/bin/opencode",
    )
    @patch("gamedev_agent.infrastructure.opencode.opencode_client.subprocess.run")
    def test_execute_does_not_set_agent_by_default(self, run, which):
        client = OpenCodeClient()
        run.return_value = MagicMock(stdout="Analysis completed", stderr="")

        client.execute(
            prompt="Analyze repository.",
            working_directory=self.working_directory,
        )

        command = run.call_args.args[0]

        self.assertNotIn("--agent", command)
        self.assertEqual(command[-1], "Analyze repository.")

if __name__ == "__main__":
    unittest.main()
