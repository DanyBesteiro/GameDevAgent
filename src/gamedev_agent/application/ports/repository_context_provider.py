from pathlib import Path
from typing import Protocol

from gamedev_agent.domain.code_editor.entities.repository_context import (
    RepositoryContext,
)


class RepositoryContextProvider(Protocol):

    def analyze(
        self,
        working_directory: Path,
    ) -> RepositoryContext:
        ...
