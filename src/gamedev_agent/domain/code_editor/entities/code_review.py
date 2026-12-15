from dataclasses import dataclass

from gamedev_agent.domain.code_editor.value_objects.review_severity import (
    ReviewSeverity,
)


@dataclass(frozen=True, slots=True)
class ReviewFinding:
    severity: ReviewSeverity
    description: str
    file_path: str | None = None
    line: int | None = None
    recommendation: str | None = None

    def __post_init__(self) -> None:
        if not self.description.strip():
            raise ValueError("Finding description cannot be empty.")

        if self.line is not None and self.line < 1:
            raise ValueError("Line number must be greater than zero.")


@dataclass(frozen=True, slots=True)
class CodeReview:
    summary: str
    findings: tuple[ReviewFinding, ...]

    def __post_init__(self) -> None:
        if not self.summary.strip():
            raise ValueError("Review summary cannot be empty.")

    @property
    def has_blocking_findings(self) -> bool:
        return any(
            finding.severity in (
                ReviewSeverity.ERROR,
                ReviewSeverity.CRITICAL,
            )
            for finding in self.findings
        )

    @property
    def is_approved(self) -> bool:
        return not self.has_blocking_findings