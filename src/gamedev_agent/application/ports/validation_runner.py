from pathlib import Path
from typing import Protocol


class ValidationRunner(Protocol):

    def run(
        self,
        working_directory: Path,
        commands: list[list[str]],
    ) -> None:
        ...
