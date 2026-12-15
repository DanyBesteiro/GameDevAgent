
import json
from json import JSONDecodeError
from pathlib import Path
from typing import Any

from gamedev_agent.application.ports.code_executor import CodeExecutor
from gamedev_agent.application.ports.opencode_executor import OpenCodeExecutor
from gamedev_agent.domain.code_editor.entities.implementation_plan import (
    ImplementationPlan,
)
from gamedev_agent.domain.code_editor.entities.implementation_result import (
    ImplementationResult,
)


class CodeExecutionError(Exception):
    """Raised when an implementation cannot be executed."""


class OpenCodeCodeExecutor(CodeExecutor):
    def __init__(self, executor: OpenCodeExecutor) -> None:
        self.executor = executor

    def implement(
        self,
        plan: ImplementationPlan,
        working_directory: Path,
    ) -> ImplementationResult:

        if not working_directory.is_dir():
            raise ValueError(
                f"Working directory does not exist: {working_directory}"
            )

        self._validate_plan_paths(plan)

        prompt = self._build_prompt(plan)

        try:
            output = self.executor.execute(
                prompt=prompt,
                working_directory=working_directory,
            )
        except Exception as error:
            raise CodeExecutionError(
                f"OpenCode implementation failed: {error}"
            ) from error

        data = self._parse_output(output)

        return self._build_result(data, output)

    def _validate_plan_paths(self, plan: ImplementationPlan) -> None:
        for step in plan.steps:
            for file_path in step.files:
                path = Path(file_path)

                if path.is_absolute() or ".." in path.parts:
                    raise ValueError(
                        f"Implementation plan contains an unsafe path: "
                        f"{file_path}"
                    )

    def _build_prompt(self, plan: ImplementationPlan) -> str:
        steps = [
            {
                "description": step.description,
                "files": step.files,
            }
            for step in plan.steps
        ]

        implementation_plan = {
            "summary": plan.summary,
            "steps": steps,
            "acceptance_criteria": plan.acceptance_criteria,
        }

        return f"""
You are the implementation component of GameDevAgent.

Your responsibility is to implement the supplied plan in the current
repository.

IMPLEMENTATION PLAN:
{json.dumps(implementation_plan, ensure_ascii=False, indent=2)}

RULES:
- Implement the plan in the order provided.
- Inspect existing code before changing it.
- Follow the repository's existing architecture and conventions.
- Make only changes necessary to implement the plan.
- Prefer small, cohesive changes.
- Do not modify files outside the current repository.
- Do not access or modify Git metadata, credentials or secrets.
- Do not create commits, push branches, create pull requests or merge.
- Do not claim that tests passed unless you actually ran them.
- Do not silently skip an implementation step.
- If a step cannot be completed, explain why in the warnings.
- Do not invent files or claim changes that were not made.

When implementation is complete, return ONLY a valid JSON object.
Do not use Markdown fences or additional text.

Required response structure:

{{
    "summary": "Brief description of the implementation",
    "changed_files": [
        "relative/path/to/changed-file"
    ],
    "warnings": [
        "Unresolved issue or limitation"
    ]
}}
""".strip()

    def _parse_output(self, output: str) -> dict[str, Any]:
        if not output.strip():
            raise CodeExecutionError(
                "OpenCode returned an empty implementation response."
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

        raise CodeExecutionError(
            "OpenCode did not return a valid implementation response."
        )

    def _build_result(
        self,
        data: dict[str, Any],
        output: str,
    ) -> ImplementationResult:

        summary = data.get("summary")
        changed_files = data.get("changed_files", [])
        warnings = data.get("warnings", [])

        if not isinstance(summary, str) or not summary.strip():
            raise CodeExecutionError(
                "Implementation summary is missing or invalid."
            )

        if not isinstance(changed_files, list) or not all(
            isinstance(file, str) and file.strip()
            for file in changed_files
        ):
            raise CodeExecutionError(
                "Implementation changed_files must be a list of valid paths."
            )

        if not isinstance(warnings, list) or not all(
            isinstance(warning, str) and warning.strip()
            for warning in warnings
        ):
            raise CodeExecutionError(
                "Implementation warnings must be a list of valid strings."
            )

        return ImplementationResult(
            summary=summary,
            output=output,
            changed_files=tuple(changed_files),
            warnings=tuple(warnings),
        )
