from typing import NotRequired, TypedDict


class GitHubPublicationState(TypedDict):
    # Input
    task: str
    working_directory: str
    base_branch: str
    head_branch: str
    pr_title: str
    pr_body: str
    validation_commands: list[list[str]]

    # Execution
    status: NotRequired[str]
    result: NotRequired[str]
    commit_hash: NotRequired[str]
    pull_request_url: NotRequired[str]

    # Error handling
    failed_at: NotRequired[str]
    error: NotRequired[str]
