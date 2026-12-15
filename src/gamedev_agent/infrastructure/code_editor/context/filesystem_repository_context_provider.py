import os
from collections import Counter
from pathlib import Path

from gamedev_agent.domain.code_editor.entities.repository_context import (
    RepositoryContext,
)


class FileSystemRepositoryContextProvider:

    IGNORED_DIRECTORIES = {
        ".git",
        ".venv",
        "venv",
        "env",
        "node_modules",
        "vendor",
        "__pycache__",
        ".pytest_cache",
        ".mypy_cache",
        ".ruff_cache",
        ".idea",
        "dist",
        "build",
        "coverage",
        ".next",
        ".nuxt",
        "target",
    }

    SENSITIVE_FILES = {
        ".env",
        ".env.local",
        ".env.production",
        "id_rsa",
        "id_ed25519",
        "credentials.json",
        "secrets.json",
    }

    IMPORTANT_FILE_NAMES = {
        "readme.md",
        "readme.rst",
        "composer.json",
        "package.json",
        "pyproject.toml",
        "requirements.txt",
        "manage.py",
        "dockerfile",
        "docker-compose.yml",
        "compose.yml",
        "compose.yaml",
        "makefile",
        "pom.xml",
        "go.mod",
        "cargo.toml",
        "artisan",
        "index.html",
        "index.js",
        "main.py",
        "app.py",
        "bin/console",
    }

    CONVENTION_FILES = {
        ".editorconfig",
        ".prettierrc",
        ".prettierrc.json",
        "prettier.config.js",
        "eslint.config.js",
        ".eslintrc",
        ".eslintrc.json",
        ".php-cs-fixer.php",
        ".php-cs-fixer.dist.php",
        "phpstan.neon",
        "phpstan.neon.dist",
        "phpunit.xml",
        "phpunit.xml.dist",
        "pytest.ini",
        "ruff.toml",
        ".ruff.toml",
        "mypy.ini",
        "tox.ini",
    }

    TEXT_FILES = {
        "readme.md",
        "readme.rst",
        "composer.json",
        "package.json",
        "pyproject.toml",
        "requirements.txt",
        "setup.py",
        "pom.xml",
        "go.mod",
        "cargo.toml",
    }

    LANGUAGE_EXTENSIONS = {
        ".py": "Python",
        ".php": "PHP",
        ".js": "JavaScript",
        ".jsx": "JavaScript",
        ".ts": "TypeScript",
        ".tsx": "TypeScript",
        ".java": "Java",
        ".cs": "C#",
        ".go": "Go",
        ".rs": "Rust",
        ".rb": "Ruby",
        ".swift": "Swift",
        ".kt": "Kotlin",
        ".html": "HTML",
        ".css": "CSS",
        ".scss": "SCSS",
        ".sql": "SQL",
    }

    FRAMEWORK_MARKERS = {
        "Symfony": ("symfony/framework-bundle",),
        "Laravel": ("laravel/framework",),
        "Django": ("django",),
        "FastAPI": ("fastapi",),
        "Flask": ("flask",),
        "React": ('"react"',),
        "Vue": ('"vue"',),
        "Angular": ("@angular/core",),
        "Phaser": ('"phaser"',),
        "Spring": ("spring-boot",),
        "Express": ('"express"',),
    }

    def __init__(
        self,
        max_files: int = 2000,
        max_file_size: int = 64 * 1024,
    ) -> None:
        if max_files < 1:
            raise ValueError("Maximum number of files must be positive.")

        if max_file_size < 1:
            raise ValueError("Maximum file size must be positive.")

        self.max_files = max_files
        self.max_file_size = max_file_size

    def analyze(self, working_directory: Path) -> RepositoryContext:
        if not working_directory.exists():
            raise ValueError("Working directory does not exist.")

        if not working_directory.is_dir():
            raise ValueError("Working directory must be a directory.")

        project_root = working_directory.resolve()

        files = self._discover_files(project_root)

        languages = self._detect_languages(files)
        project_contents = self._read_project_files(project_root, files)
        frameworks = self._detect_frameworks(project_contents)
        important_files = self._find_important_files(files)
        conventions = self._find_conventions(files)

        summary = self._build_summary(
            project_root,
            languages,
            frameworks,
            project_contents,
        )

        return RepositoryContext(
            project_root=project_root,
            project_name=project_root.name,
            summary=summary,
            languages=languages,
            frameworks=frameworks,
            important_files=important_files,
            conventions=conventions,
        )

    def _discover_files(self, project_root: Path) -> tuple[str, ...]:
        discovered_files: list[str] = []

        for current_root, directories, filenames in os.walk(
            project_root,
            topdown=True,
            followlinks=False,
        ):
            directories[:] = sorted(
                directory
                for directory in directories
                if directory not in self.IGNORED_DIRECTORIES
                and not (Path(current_root) / directory).is_symlink()
            )

            for filename in sorted(filenames):
                if filename.lower() in self.SENSITIVE_FILES:
                    continue

                file_path = Path(current_root) / filename

                if file_path.is_symlink() or not file_path.is_file():
                    continue

                try:
                    relative_path = file_path.relative_to(
                        project_root
                    ).as_posix()
                except ValueError:
                    continue

                discovered_files.append(relative_path)

                if len(discovered_files) >= self.max_files:
                    return tuple(discovered_files)

        return tuple(discovered_files)

    def _detect_languages(
        self,
        files: tuple[str, ...],
    ) -> tuple[str, ...]:
        counts: Counter[str] = Counter()

        for file in files:
            language = self.LANGUAGE_EXTENSIONS.get(
                Path(file).suffix.lower()
            )

            if language:
                counts[language] += 1

        return tuple(
            language
            for language, _ in counts.most_common()
        )

    def _read_project_files(
        self,
        project_root: Path,
        files: tuple[str, ...],
    ) -> dict[str, str]:
        contents: dict[str, str] = {}

        for relative_path in files:
            filename = Path(relative_path).name.lower()

            if filename not in self.TEXT_FILES:
                continue

            file_path = project_root / relative_path

            try:
                if file_path.stat().st_size > self.max_file_size:
                    continue

                contents[relative_path] = file_path.read_text(
                    encoding="utf-8"
                )

            except (OSError, UnicodeDecodeError):
                continue

        return contents

    def _detect_frameworks(
        self,
        project_contents: dict[str, str],
    ) -> tuple[str, ...]:
        searchable_content = "\n".join(
            project_contents.values()
        ).lower()

        frameworks = []

        for framework, markers in self.FRAMEWORK_MARKERS.items():
            if any(marker in searchable_content for marker in markers):
                frameworks.append(framework)

        return tuple(frameworks)

    def _find_important_files(
        self,
        files: tuple[str, ...],
    ) -> tuple[str, ...]:
        important = []

        for file in files:
            normalized = file.lower()
            filename = Path(file).name.lower()

            if (
                normalized in self.IMPORTANT_FILE_NAMES
                or filename in self.IMPORTANT_FILE_NAMES
            ):
                important.append(file)

        return tuple(important[:30])

    def _find_conventions(
        self,
        files: tuple[str, ...],
    ) -> tuple[str, ...]:
        conventions = []

        for file in files:
            filename = Path(file).name.lower()

            if filename in self.CONVENTION_FILES:
                conventions.append(file)

        return tuple(conventions)

    def _build_summary(
        self,
        project_root: Path,
        languages: tuple[str, ...],
        frameworks: tuple[str, ...],
        project_contents: dict[str, str],
    ) -> str:
        readme = next(
            (
                content
                for path, content in project_contents.items()
                if Path(path).name.lower() in ("readme.md", "readme.rst")
            ),
            None,
        )

        if readme:
            paragraphs = [
                line.strip()
                for line in readme.splitlines()
                if line.strip()
                and not line.strip().startswith("#")
                and not line.strip().startswith("![")
            ]

            if paragraphs:
                return paragraphs[0][:500]

        description = f"Repository: {project_root.name}."

        if languages:
            description += f" Main languages: {', '.join(languages)}."

        if frameworks:
            description += f" Detected frameworks: {', '.join(frameworks)}."

        if not languages and not frameworks:
            description += " No languages or frameworks detected."

        return description
