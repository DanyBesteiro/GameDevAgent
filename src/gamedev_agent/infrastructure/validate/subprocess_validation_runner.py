import subprocess
from pathlib import Path


class ValidationError(Exception):
    """Raised when a validation command fails."""


class SubprocessValidationRunner:

    def __init__(self, timeout: int = 600) -> None:
        self.timeout = timeout

    def run(
        self,
        working_directory: Path,
        commands: list[list[str]],
    ) -> None:
        if not working_directory.is_dir():
            raise ValueError(
                f"Invalid working directory: {working_directory}"
            )

        if not commands:
            raise ValueError(
                "At least one validation command is required."
            )

        for command in commands:
            if not command or not command[0].strip():
                raise ValueError("Validation command cannot be empty.")

            try:
                subprocess.run(
                    command,
                    cwd=working_directory,
                    capture_output=True,
                    text=True,
                    timeout=self.timeout,
                    check=True,
                )

            except subprocess.TimeoutExpired as error:
                raise ValidationError(
                    f"Validation timed out: {command[0]}"
                ) from error

            except subprocess.CalledProcessError as error:
                output = error.stderr.strip() or error.stdout.strip()

                raise ValidationError(
                    f"Validation failed: {' '.join(command)}\n{output}"
                ) from error

            except FileNotFoundError as error:
                raise ValidationError(
                    f"Validation executable not found: {command[0]}"
                ) from error
