from typing import Protocol

from gamedev_agent.domain.code_editor.entities.repository_context import (
    RepositoryContext,
)
from gamedev_agent.domain.code_editor.entities.implementation_plan import (
    ImplementationPlan,
)


class TaskPlanner(Protocol):

    def create_plan(
        self,
        task: str,
        context: RepositoryContext,
    ) -> ImplementationPlan:
        ...
