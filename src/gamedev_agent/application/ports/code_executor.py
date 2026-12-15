from pathlib import Path
from typing import Protocol

from gamedev_agent.domain.code_editor.entities.implementation_plan import (
    ImplementationPlan,
)
from gamedev_agent.domain.code_editor.entities.implementation_result import (
    ImplementationResult,
)


class CodeExecutor(Protocol):

    def implement(
        self,
        plan: ImplementationPlan,
        working_directory: Path,
    ) -> ImplementationResult:
        ...
