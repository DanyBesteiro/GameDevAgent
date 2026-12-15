
import shutil
import subprocess
from pathlib import Path


class OpenCodeError(Exception):
    """Base exception for OpenCode execution errors."""


class OpenCodeNotFoundError(OpenCodeError):
    """Raised when OpenCode is not installed."""


class OpenCodeExecutionError(OpenCodeError):
    """Raised when OpenCode execution fails."""


class OpenCodeClient:

    def __init__(
        self,
        executable: str = "opencode",
        timeout: int = 600,
        agent: str | None = None,
    ) -> None:
        self.executable = executable
        self.timeout = timeout
        self.agent = agent

    def get_version(self) -> str:
        executable_path = shutil.which(self.executable)

        if executable_path is None:
            raise OpenCodeNotFoundError(
                f"OpenCode executable not found: {self.executable}"
            )

        try:
            result = subprocess.run(
                [executable_path, "--version"],
                capture_output=True,
                text=True,
                check=True,
                timeout=10,
            )

            return result.stdout.strip()

        except subprocess.SubprocessError as error:
            raise OpenCodeExecutionError(
                f"Could not retrieve OpenCode version: {error}"
            ) from error

    def execute(
        self,
        prompt: str,
        working_directory: Path,
    ) -> str:

        executable_path = shutil.which(self.executable)

        if executable_path is None:
            raise OpenCodeNotFoundError(
                f"OpenCode executable not found: {self.executable}"
            )

        if not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        if not working_directory.is_dir():
            raise ValueError(
                f"Working directory does not exist: {working_directory}"
            )

        command = [
            executable_path,
            "run",
        ]

        if self.agent:
            command.extend(["--agent", self.agent])

        command.append(prompt)

        try:
            result = subprocess.run(
                command,
                cwd=working_directory,
                capture_output=True,
                text=True,
                timeout=self.timeout,
                check=True,
            )

            return result.stdout.strip()

        except subprocess.TimeoutExpired as error:
            raise OpenCodeExecutionError(
                f"OpenCode execution timed out after {self.timeout}s."
            ) from error

        except subprocess.CalledProcessError as error:
            raise OpenCodeExecutionError(
                f"OpenCode execution failed: {error.stderr.strip()}"
            ) from error
