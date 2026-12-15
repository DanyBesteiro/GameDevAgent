from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ImplementationResult:
    summary: str
    output: str
    changed_files: tuple[str, ...] = ()
    warnings: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not self.summary.strip():
            raise ValueError("Implementation summary cannot be empty.")

        if not self.output.strip():
            raise ValueError("Implementation output cannot be empty.")