
from pathlib import Path
from typing import Protocol


class GitRepository(Protocol):

    def is_repository(
        self,
        working_directory: Path,
    ) -> bool:
        ...

    def get_current_branch(
        self,
        working_directory: Path,
    ) -> str:
        ...

    def has_uncommitted_changes(
        self,
        working_directory: Path,
    ) -> bool:
        ...

    def create_branch(
        self,
        working_directory: Path,
        branch_name: str,
    ) -> None:
        ...

    def commit(
        self,
        working_directory: Path,
        message: str,
    ) -> str:
        ...

    def push(
        self,
        working_directory: Path,
        branch_name: str,
    ) -> None:
        ...
