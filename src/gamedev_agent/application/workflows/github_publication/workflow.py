from pathlib import Path

from langgraph.graph import END, START, StateGraph

from gamedev_agent.application.ports.git_repository import GitRepository
from gamedev_agent.application.ports.opencode_executor import OpenCodeExecutor
from gamedev_agent.application.ports.pull_request_provider import PullRequestProvider
from gamedev_agent.application.ports.validation_runner import ValidationRunner

from gamedev_agent.application.workflows.github_publication.state import (
    GitHubPublicationState,
)

from gamedev_agent.application.workflows.github_publication.nodes import (
    create_validate_repository_node,
    create_branch_node,
    create_execute_task_node,
    create_validation_node,
    create_commit_node,
    create_push_node,
    create_pull_request_node,
    route_after_step,
)


class GitHubPublicationWorkflow:

    def __init__(
        self,
        git_repository: GitRepository,
        executor: OpenCodeExecutor,
        validation_runner: ValidationRunner,
        pull_request_provider: PullRequestProvider,
    ) -> None:

        builder = StateGraph(GitHubPublicationState)

        builder.add_node(
            "validate_repository",
            create_validate_repository_node(git_repository),
        )
        builder.add_node(
            "create_branch",
            create_branch_node(git_repository),
        )
        builder.add_node(
            "execute_task",
            create_execute_task_node(executor),
        )
        builder.add_node(
            "run_validations",
            create_validation_node(validation_runner),
        )
        builder.add_node(
            "create_commit",
            create_commit_node(git_repository),
        )
        builder.add_node(
            "push_branch",
            create_push_node(git_repository),
        )
        builder.add_node(
            "create_pull_request",
            create_pull_request_node(pull_request_provider),
        )

        builder.add_edge(START, "validate_repository")

        steps = [
            ("validate_repository", "create_branch"),
            ("create_branch", "execute_task"),
            ("execute_task", "run_validations"),
            ("run_validations", "create_commit"),
            ("create_commit", "push_branch"),
            ("push_branch", "create_pull_request"),
        ]

        for current_step, next_step in steps:
            builder.add_conditional_edges(
                current_step,
                route_after_step,
                {
                    "continue": next_step,
                    "end": END,
                },
            )

        builder.add_edge("create_pull_request", END)

        self.graph = builder.compile()

    def execute(
        self,
        task: str,
        working_directory: Path,
        base_branch: str,
        head_branch: str,
        pr_title: str,
        pr_body: str,
        validation_commands: list[list[str]],
    ) -> GitHubPublicationState:

        if not task.strip():
            raise ValueError("Task cannot be empty.")

        initial_state: GitHubPublicationState = {
            "task": task,
            "working_directory": str(working_directory.resolve()),
            "base_branch": base_branch,
            "head_branch": head_branch,
            "pr_title": pr_title,
            "pr_body": pr_body,
            "validation_commands": validation_commands,
            "status": "pending",
        }

        return self.graph.invoke(initial_state)
