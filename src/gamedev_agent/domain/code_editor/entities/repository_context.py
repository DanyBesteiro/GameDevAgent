from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class RepositoryContext:
    project_root: Path
    project_name: str
    summary: str

    languages: tuple[str, ...] = ()
    frameworks: tuple[str, ...] = ()
    important_files: tuple[str, ...] = ()
    conventions: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not self.project_name.strip():
            raise ValueError("Project name cannot be empty.")

        if not self.summary.strip():
            raise ValueError("Project summary cannot be empty.")