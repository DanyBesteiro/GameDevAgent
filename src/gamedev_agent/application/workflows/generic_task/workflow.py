
from pathlib import Path

from langgraph.graph import END, START, StateGraph

from gamedev_agent.application.ports.opencode_executor import (
    OpenCodeExecutor,
)
from gamedev_agent.application.workflows.generic_task.nodes import (
    create_execute_task_node,
)
from gamedev_agent.application.workflows.generic_task.state import (
    GenericTaskState,
)


class GenericTaskWorkflow:

    def __init__(
        self,
        executor: OpenCodeExecutor,
    ) -> None:

        builder = StateGraph(GenericTaskState)

        builder.add_node(
            "execute_task",
            create_execute_task_node(executor),
        )

        builder.add_edge(START, "execute_task")
        builder.add_edge("execute_task", END)

        self._graph = builder.compile()

    def execute(
        self,
        task: str,
        working_directory: Path,
    ) -> GenericTaskState:

        if not task.strip():
            raise ValueError("Task cannot be empty.")

        return self._graph.invoke(
            {
                "task": task,
                "working_directory": str(working_directory),
            }
        )
