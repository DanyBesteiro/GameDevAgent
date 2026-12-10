from pathlib import Path
from typing import Callable

from gamedev_agent.application.ports.git_repository import GitRepository
from gamedev_agent.application.ports.opencode_executor import OpenCodeExecutor
from gamedev_agent.application.ports.pull_request_provider import PullRequestProvider
from gamedev_agent.application.ports.validation_runner import ValidationRunner

from gamedev_agent.application.workflows.github_publication.state import (
    GitHubPublicationState,
)


def create_validate_repository_node(
    git_repository: GitRepository,
) -> Callable:
    def validate_repository(
        state: GitHubPublicationState,
    ) -> dict:
        try:
            working_directory = Path(state["working_directory"])

            if not git_repository.is_repository(working_directory):
                raise ValueError("The directory is not a Git repository.")

            if git_repository.has_uncommitted_changes(working_directory):
                raise ValueError(
                    "The repository contains uncommitted changes."
                )

            current_branch = git_repository.get_current_branch(
                working_directory
            )

            if current_branch != state["base_branch"]:
                raise ValueError(
                    f"Expected base branch '{state['base_branch']}', "
                    f"but current branch is '{current_branch}'."
                )

            if state["head_branch"] in ("main", "master"):
                raise ValueError(
                    "The working branch cannot be main or master."
                )

            if not state["validation_commands"]:
                raise ValueError(
                    "At least one validation command is required."
                )

            return {"status": "pending"}

        except Exception as error:
            return {
                "status": "failed",
                "failed_at": "validate_repository",
                "error": str(error),
            }

    return validate_repository


def create_branch_node(
    git_repository: GitRepository,
) -> Callable:
    def create_branch(
        state: GitHubPublicationState,
    ) -> dict:
        try:
            git_repository.create_branch(
                Path(state["working_directory"]),
                state["head_branch"],
            )

            return {"status": "pending"}

        except Exception as error:
            return {
                "status": "failed",
                "failed_at": "create_branch",
                "error": str(error),
            }

    return create_branch


def create_execute_task_node(
    executor: OpenCodeExecutor,
) -> Callable:
    def execute_task(
        state: GitHubPublicationState,
    ) -> dict:
        try:
            result = executor.execute(
                prompt=state["task"],
                working_directory=Path(state["working_directory"]),
            )

            if not result.strip():
                raise ValueError("OpenCode returned an empty result.")

            return {"result": result, "status": "pending"}

        except Exception as error:
            return {
                "status": "failed",
                "failed_at": "execute_task",
                "error": str(error),
            }

    return execute_task


def create_validation_node(
    validation_runner: ValidationRunner,
) -> Callable:
    def run_validations(
        state: GitHubPublicationState,
    ) -> dict:
        try:
            validation_runner.run(
                working_directory=Path(state["working_directory"]),
                commands=state["validation_commands"],
            )

            return {"status": "pending"}

        except Exception as error:
            return {
                "status": "failed",
                "failed_at": "run_validations",
                "error": str(error),
            }

    return run_validations


def create_commit_node(
    git_repository: GitRepository,
) -> Callable:
    def create_commit(
        state: GitHubPublicationState,
    ) -> dict:
        try:
            commit_hash = git_repository.commit(
                working_directory=Path(state["working_directory"]),
                message=state["pr_title"],
            )

            return {
                "commit_hash": commit_hash,
                "status": "pending",
            }

        except Exception as error:
            return {
                "status": "failed",
                "failed_at": "create_commit",
                "error": str(error),
            }

    return create_commit


def create_push_node(
    git_repository: GitRepository,
) -> Callable:
    def push_branch(
        state: GitHubPublicationState,
    ) -> dict:
        try:
            git_repository.push(
                working_directory=Path(state["working_directory"]),
                branch_name=state["head_branch"],
            )

            return {"status": "pending"}

        except Exception as error:
            return {
                "status": "failed",
                "failed_at": "push_branch",
                "error": str(error),
            }

    return push_branch


def create_pull_request_node(
    pull_request_provider: PullRequestProvider,
) -> Callable:
    def create_pull_request(
        state: GitHubPublicationState,
    ) -> dict:
        try:
            url = pull_request_provider.create_pull_request(
                working_directory=Path(state["working_directory"]),
                title=state["pr_title"],
                body=state["pr_body"],
                head_branch=state["head_branch"],
                base_branch=state["base_branch"],
            )

            return {
                "pull_request_url": url,
                "status": "completed",
            }

        except Exception as error:
            return {
                "status": "failed",
                "failed_at": "create_pull_request",
                "error": str(error),
            }

    return create_pull_request


def route_after_step(
    state: GitHubPublicationState,
) -> str:
    if state.get("status") == "failed":
        return "end"

    return "continue"