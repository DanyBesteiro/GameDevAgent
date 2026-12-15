from pathlib import Path
from typing import Protocol

from gamedev_agent.domain.code_editor.entities.implementation_plan import (
    ImplementationPlan,
)
from gamedev_agent.domain.code_editor.entities.implementation_result import (
    ImplementationResult,
)
from gamedev_agent.domain.code_editor.entities.code_review import (
    CodeReview,
)


class CodeReviewer(Protocol):

    def review(
        self,
        task: str,
        plan: ImplementationPlan,
        implementation: ImplementationResult,
        working_directory: Path,
    ) -> CodeReview:
        ...
