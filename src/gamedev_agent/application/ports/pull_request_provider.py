
from pathlib import Path
from typing import Protocol


class PullRequestProvider(Protocol):

    def create_pull_request(
        self,
        working_directory: Path,
        title: str,
        body: str,
        head_branch: str,
        base_branch: str,
    ) -> str:
        ...

    def find_pull_request(
        self,
        working_directory: Path,
        head_branch: str,
        base_branch: str,
    ) -> str | None:
        ...
