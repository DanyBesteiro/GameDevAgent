
import json
from json import JSONDecodeError
from typing import Any

from gamedev_agent.application.ports.opencode_executor import OpenCodeExecutor
from gamedev_agent.domain.code_editor.entities.implementation_plan import (
    ImplementationPlan,
    ImplementationStep,
)
from gamedev_agent.domain.code_editor.entities.repository_context import (
    RepositoryContext,
)


class TaskPlanningError(Exception):
    """Raised when an implementation plan cannot be generated."""


class OpenCodeTaskPlanner:

    MAX_STEPS = 12
    MAX_ACCEPTANCE_CRITERIA = 12

    def __init__(self, executor: OpenCodeExecutor) -> None:
        self.executor = executor

    def create_plan(
        self,
        task: str,
        context: RepositoryContext,
    ) -> ImplementationPlan:

        if not task.strip():
            raise ValueError("Task cannot be empty.")

        prompt = self._build_prompt(task, context)

        output = self.executor.execute(
            prompt=prompt,
            working_directory=context.project_root,
        )

        data = self._parse_output(output)

        return self._build_plan(data)

    def _build_prompt(
        self,
        task: str,
        context: RepositoryContext,
    ) -> str:

        repository_context = {
            "project_name": context.project_name,
            "summary": context.summary,
            "languages": context.languages,
            "frameworks": context.frameworks,
            "important_files": context.important_files,
            "conventions": context.conventions,
        }

        return f"""
You are the software planning component of GameDevAgent.

YOUR ROLE:
Analyze a development task and produce a practical implementation plan.
You must NOT implement the task.

TASK:
{task}

REPOSITORY CONTEXT:
{json.dumps(repository_context, ensure_ascii=False)}

ANALYSIS RULES:
- Use the supplied repository context as your starting point.
- Inspect only the files necessary to understand the task.
- Do not recursively inspect the entire repository.
- Do not inspect dependency or generated directories.
- Do not create, edit, delete or modify files.
- Do not execute commands that modify the repository.
- Do not invent files, classes, methods or technologies.
- Identify existing files that are likely to require changes.
- Prefer small, cohesive and independently verifiable steps.
- Order steps by dependency and implementation priority.
- Define objective acceptance criteria.
- If information is insufficient, explicitly mention it in the summary.
- Maximum 12 implementation steps.
- Maximum 12 acceptance criteria.

OUTPUT:
Return ONLY one valid JSON object.
Do not use Markdown fences.
Do not include explanations outside the JSON.

Required structure:

{{
    "summary": "Implementation plan summary",
    "steps": [
        {{
            "description": "Specific implementation action",
            "files": ["relative/path/to/file"]
        }}
    ],
    "acceptance_criteria": [
        "Objective and verifiable criterion"
    ]
}}
""".strip()

    def _parse_output(self, output: str) -> dict[str, Any]:
        if not output.strip():
            raise TaskPlanningError(
                "OpenCode returned an empty response."
            )

        decoder = json.JSONDecoder()

        for index, character in enumerate(output):
            if character != "{":
                continue

            try:
                data, _ = decoder.raw_decode(output[index:])
            except JSONDecodeError:
                continue

            if isinstance(data, dict):
                return data

        raise TaskPlanningError(
            "OpenCode did not return a valid JSON implementation plan."
        )

    def _build_plan(
        self,
        data: dict[str, Any],
    ) -> ImplementationPlan:

        summary = data.get("summary")
        steps_data = data.get("steps")
        criteria = data.get("acceptance_criteria")

        if not isinstance(summary, str) or not summary.strip():
            raise TaskPlanningError("Plan summary is missing or invalid.")

        if not isinstance(steps_data, list) or not steps_data:
            raise TaskPlanningError("Plan must contain at least one step.")

        if len(steps_data) > self.MAX_STEPS:
            raise TaskPlanningError("Plan exceeds the maximum number of steps.")

        if not isinstance(criteria, list) or not criteria:
            raise TaskPlanningError(
                "Plan must contain acceptance criteria."
            )

        if len(criteria) > self.MAX_ACCEPTANCE_CRITERIA:
            raise TaskPlanningError(
                "Plan exceeds the maximum number of acceptance criteria."
            )

        steps = []

        for step_data in steps_data:

            if not isinstance(step_data, dict):
                raise TaskPlanningError("Invalid implementation step.")

            description = step_data.get("description")
            files = step_data.get("files", [])

            if not isinstance(description, str) or not description.strip():
                raise TaskPlanningError(
                    "Implementation step description is missing or invalid."
                )

            if not isinstance(files, list) or not all(
                isinstance(file, str) and file.strip()
                for file in files
            ):
                raise TaskPlanningError(
                    "Implementation step files must be a list of valid paths."
                )

            steps.append(
                ImplementationStep(
                    description=description,
                    files=tuple(files),
                )
            )

        if not all(
            isinstance(criterion, str) and criterion.strip()
            for criterion in criteria
        ):
            raise TaskPlanningError(
                "Acceptance criteria contain invalid values."
            )

        return ImplementationPlan(
            summary=summary,
            steps=tuple(steps),
            acceptance_criteria=tuple(criteria),
        )
