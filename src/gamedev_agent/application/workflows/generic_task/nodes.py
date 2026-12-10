
from pathlib import Path
from typing import Callable

from gamedev_agent.application.ports.opencode_executor import (
    OpenCodeExecutor,
)
from gamedev_agent.application.workflows.generic_task.state import (
    GenericTaskState,
)


def create_execute_task_node(
    executor: OpenCodeExecutor,
) -> Callable[[GenericTaskState], dict[str, str]]:

    def execute_task(
        state: GenericTaskState,
    ) -> dict[str, str]:

        result = executor.execute(
            prompt=state["task"],
            working_directory=Path(state["working_directory"]),
        )

        return {
            "result": result,
        }

    return execute_task
