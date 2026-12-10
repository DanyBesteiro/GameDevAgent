
import unittest

from gamedev_agent.application.ports.pull_request_provider import (
    PullRequestProvider,
)


class FakePullRequestProvider:
    def __init__(self) -> None:
        self.pull_requests: dict[tuple[str, str], str] = {}

    def create_pull_request(
        self,
        title: str,
        body: str,
        head_branch: str,
        base_branch: str,
    ) -> str:
        url = f"https://github.com/example/repo/pull/{len(self.pull_requests) + 1}"
        self.pull_requests[(head_branch, base_branch)] = url
        return url

    def find_pull_request(
        self,
        head_branch: str,
        base_branch: str,
    ) -> str | None:
        return self.pull_requests.get((head_branch, base_branch))


class PullRequestProviderTestCase(unittest.TestCase):

    def setUp(self) -> None:
        self.provider: PullRequestProvider = FakePullRequestProvider()

    def test_create_pull_request_returns_url(self) -> None:
        url = self.provider.create_pull_request(
            title="Fix player movement",
            body="Implements the player movement fix.",
            head_branch="feature/player-movement",
            base_branch="main",
        )

        self.assertEqual(
            "https://github.com/example/repo/pull/1",
            url,
        )

    def test_find_pull_request_returns_existing_url(self) -> None:
        self.provider.create_pull_request(
            title="Fix player movement",
            body="Implements the player movement fix.",
            head_branch="feature/player-movement",
            base_branch="main",
        )

        url = self.provider.find_pull_request(
            head_branch="feature/player-movement",
            base_branch="main",
        )

        self.assertEqual(
            "https://github.com/example/repo/pull/1",
            url,
        )

    def test_find_pull_request_returns_none_when_not_found(self) -> None:
        url = self.provider.find_pull_request(
            head_branch="feature/nonexistent",
            base_branch="main",
        )

        self.assertIsNone(url)


if __name__ == "__main__":
    unittest.main()
