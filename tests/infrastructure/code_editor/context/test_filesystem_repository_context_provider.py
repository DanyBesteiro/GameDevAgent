
import json
import tempfile
import unittest

from pathlib import Path

from gamedev_agent.infrastructure.code_editor.context.filesystem_repository_context_provider import (
    FileSystemRepositoryContextProvider,
)


class FileSystemRepositoryContextProviderTestCase(unittest.TestCase):

    def setUp(self):
        self.temp_directory = tempfile.TemporaryDirectory()
        self.project_root = Path(self.temp_directory.name)

        self.provider = FileSystemRepositoryContextProvider()

    def tearDown(self):
        self.temp_directory.cleanup()

    def create_file(self, relative_path: str, content: str = "") -> Path:
        file_path = self.project_root / relative_path
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text(content, encoding="utf-8")
        return file_path

    def test_analyzes_repository_context(self):
        self.create_file(
            "README.md",
            "# Test Project\n\nA project for testing.",
        )
        self.create_file(
            "composer.json",
            json.dumps({
                "require": {
                    "php": "^8.4",
                    "symfony/framework-bundle": "^8.0",
                }
            }),
        )
        self.create_file("src/Controller.php", "<?php")
        self.create_file("src/Service.php", "<?php")
        self.create_file("tests/ExampleTest.php", "<?php")
        self.create_file(".editorconfig", "root = true")

        context = self.provider.analyze(self.project_root)

        self.assertEqual(context.project_name, self.project_root.name)
        self.assertEqual(context.languages, ("PHP",))
        self.assertIn("Symfony", context.frameworks)
        self.assertIn("README.md", context.important_files)
        self.assertIn(".editorconfig", context.conventions)

    def test_detects_multiple_languages(self):
        self.create_file("src/app.py", "print('hello')")
        self.create_file("src/index.js", "console.log('hello')")
        self.create_file("src/style.css", "body {}")

        context = self.provider.analyze(self.project_root)

        self.assertEqual(
            set(context.languages),
            {"Python", "JavaScript", "CSS"},
        )

    def test_ignores_generated_and_dependency_directories(self):
        self.create_file("src/test.py", "print('hello')")
        self.create_file("node_modules/package/index.js")
        self.create_file("vendor/library/index.php")
        self.create_file(".venv/lib/package.py")

        context = self.provider.analyze(self.project_root)

        self.assertEqual(context.languages, ("Python",))
        self.assertEqual(context.important_files,())

    def test_does_not_include_sensitive_files(self):
        self.create_file("src/app.py", "print('hello')")
        self.create_file(".env", "SECRET_KEY=secret")
        self.create_file(".env.local", "API_TOKEN=secret")
        self.create_file("credentials.json", '{"password": "secret"}')

        files = self.provider._discover_files(self.project_root)

        self.assertNotIn(".env", files)
        self.assertNotIn(".env.local", files)
        self.assertNotIn("credentials.json", files)

    def test_rejects_nonexistent_directory(self):
        with self.assertRaises(ValueError):
            self.provider.analyze(
                self.project_root / "nonexistent"
            )

    def test_rejects_file_instead_of_directory(self):
        file_path = self.create_file("README.md", "# Project")

        with self.assertRaises(ValueError):
            self.provider.analyze(file_path)

    def test_limits_number_of_discovered_files(self):
        for index in range(10):
            self.create_file(f"src/file_{index}.py")

        provider = FileSystemRepositoryContextProvider(max_files=5)

        files = provider._discover_files(self.project_root)

        self.assertEqual(len(files), 5)

    def test_limits_size_of_files_read(self):
        self.create_file(
            "README.md",
            "# " + ("A" * 100),
        )
        self.create_file(
            "requirements.txt",
            "fastapi",
        )

        provider = FileSystemRepositoryContextProvider(
            max_file_size=20,
        )

        context = provider.analyze(self.project_root)

        self.assertIn("FastAPI", context.frameworks)
        self.assertTrue(context.summary.startswith("Repository:"))


if __name__ == "__main__":
    unittest.main()
