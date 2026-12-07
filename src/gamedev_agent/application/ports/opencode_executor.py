from pathlib import Path
from typing import Protocol


class OpenCodeExecutor(Protocol):

    def execute(
        self,
        prompt: str,
        working_directory: Path,
    ) -> str:
        """Executes the OpenCode command with the given prompt in the specified working directory.

        Args:
            prompt (str): The prompt to be executed by OpenCode.
            working_directory (Path): The directory in which to execute the command.

        Returns:
            str: The output from the OpenCode execution.

        Raises:
            ValueError: If the prompt is empty or the working directory does not exist.
            OpenCodeNotFoundError: If the OpenCode executable is not found.
            OpenCodeExecutionError: If there is an error during execution.
        """
        ...