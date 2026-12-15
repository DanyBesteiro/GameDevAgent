from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ImplementationStep:
    description: str
    files: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not self.description.strip():
            raise ValueError("Step description cannot be empty.")


@dataclass(frozen=True, slots=True)
class ImplementationPlan:
    summary: str
    steps: tuple[ImplementationStep, ...]
    acceptance_criteria: tuple[str, ...]

    def __post_init__(self) -> None:
        if not self.summary.strip():
            raise ValueError("Plan summary cannot be empty.")

        if not self.steps:
            raise ValueError("Plan must contain at least one step.")

        if not self.acceptance_criteria:
            raise ValueError(
                "Plan must contain acceptance criteria."
            )

        if any(not criterion.strip() for criterion in self.acceptance_criteria):
            raise ValueError("Acceptance criteria cannot be empty.")