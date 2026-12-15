
import unittest
from pathlib import Path

from gamedev_agent.domain.code_editor.entities.repository_context import (
    RepositoryContext,
)
from gamedev_agent.domain.code_editor.entities.implementation_plan import (
    ImplementationPlan,
    ImplementationStep,
)
from gamedev_agent.domain.code_editor.entities.implementation_result import (
    ImplementationResult,
)
from gamedev_agent.domain.code_editor.entities.code_review import (
    CodeReview,
    ReviewFinding,
)
from gamedev_agent.domain.code_editor.value_objects.review_severity import (
    ReviewSeverity,
)


class CodeEditorEntitiesTestCase(unittest.TestCase):

    def test_creates_repository_context(self):
        context = RepositoryContext(
            project_root=Path("/workspace/GorillaZ"),
            project_name="GorillaZ",
            summary="Browser game",
            languages=("JavaScript",),
            frameworks=("Phaser",),
        )

        self.assertEqual(context.project_name, "GorillaZ")
        self.assertEqual(context.languages, ("JavaScript",))

    def test_rejects_empty_project_name(self):
        with self.assertRaises(ValueError):
            RepositoryContext(
                project_root=Path("/workspace"),
                project_name=" ",
                summary="Project",
            )

    def test_creates_implementation_plan(self):
        plan = ImplementationPlan(
            summary="Implement scoring",
            steps=(
                ImplementationStep(
                    description="Create score manager",
                    files=("src/ScoreManager.js",),
                ),
            ),
            acceptance_criteria=("Score is correctly calculated.",),
        )

        self.assertEqual(len(plan.steps), 1)

    def test_rejects_plan_without_steps(self):
        with self.assertRaises(ValueError):
            ImplementationPlan(
                summary="Implement scoring",
                steps=(),
                acceptance_criteria=("Score works.",),
            )

    def test_creates_implementation_result(self):
        result = ImplementationResult(
            summary="Scoring implemented",
            output="Implementation completed.",
            changed_files=("src/ScoreManager.js",),
        )

        self.assertEqual(len(result.changed_files), 1)

    def test_review_is_approved_without_blocking_findings(self):
        review = CodeReview(
            summary="Implementation looks good.",
            findings=(
                ReviewFinding(
                    severity=ReviewSeverity.WARNING,
                    description="Consider improving naming.",
                ),
            ),
        )

        self.assertTrue(review.is_approved)

    def test_review_is_rejected_with_errors(self):
        review = CodeReview(
            summary="Implementation contains errors.",
            findings=(
                ReviewFinding(
                    severity=ReviewSeverity.ERROR,
                    description="Missing validation.",
                ),
            ),
        )

        self.assertFalse(review.is_approved)
        self.assertTrue(review.has_blocking_findings)


if __name__ == "__main__":
    unittest.main()
