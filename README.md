# GameDevAgent

**An autonomous AI-powered agent for video game development.**

GameDevAgent is an independent project designed to assist with video game development through AI-powered workflows. It aims to analyze existing game projects, implement features, identify issues, execute tests, and improve code quality.

The project is being built around Python, LangGraph, and OpenCode, with a Docker-based environment to ensure portability and reproducibility.

## Project goals

The long-term objective is to build an autonomous development assistant capable of working with different video game repositories.

The planned workflow is:

1. **Game Development Agent** – Analyze requirements and implement game features.
2. **Code Audit** – Review architecture, code quality, and potential issues.
3. **Testing** – Execute and evaluate automated tests.
4. **Stabilization** – Identify and resolve defects.
5. **Technical Documentation** – Generate and maintain project documentation.

These capabilities are part of the development roadmap and are not all implemented yet.

## Architecture

GameDevAgent separates its own application from the repositories it operates on.

```text
GameDevAgent/
├── src/
│   └── gamedev_agent/
│       ├── application/
│       │   └── ports/
│       │       └── opencode_executor.py
│       └── infrastructure/
│           └── opencode/
│               └── opencode_client.py
│
├── tests/
│   └── infrastructure/
│       └── opencode/
│           └── test_opencode_client.py
│
├── workspace/
│   └── GorillaZ/
│
├── data/
│
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

### Main technologies

| Technology | Responsibility |
|---|---|
| Python 3.12 | Main development language |
| LangGraph | Agent orchestration and workflow management |
| OpenCode | AI-powered coding execution |
| Docker | Reproducible development environment |
| Git | Repository and version control |

### Architectural principles

- Hexagonal architecture and separation of concerns.
- Independent development agent, not coupled to a specific game.
- OpenCode integration encapsulated behind an application port.
- Docker-based execution environment.
- Reusable workflows for multiple game projects.

## Requirements

Before getting started, make sure you have:

- Git
- Docker Desktop or Docker Engine with Docker Compose
- An OpenRouter account or another OpenCode-supported AI provider

No local Python installation is required to run the application inside Docker.

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/DanyBesteiro/GameDevAgent.git

cd GameDevAgent
```

### 2. Create local directories

```bash
mkdir -p workspace \
    data/opencode-config \
    data/opencode-data \
    data/opencode-cache
```

### 3. Build the Docker image

```bash
docker compose build
```

### 4. Verify the environment

```bash
docker compose run --rm gamedev-agent bash -c '
    echo "=== Python ==="
    python --version

    echo "=== LangGraph ==="
    python -c "from langgraph.graph import StateGraph; print(\"LangGraph OK\")"

    echo "=== OpenCode ==="
    opencode --version

    echo "=== Git ==="
    git --version
'
```

## OpenCode configuration

OpenCode is used as the coding execution engine.

To authenticate with an AI provider, run:

```bash
docker compose run --rm gamedev-agent opencode auth login
```

Follow the interactive authentication process and configure your preferred provider.

For example, OpenRouter provides access to models with free usage tiers.

- [OpenCode documentation](https://opencode.ai/docs/)
- [OpenRouter](https://openrouter.ai/)
- [OpenRouter API Keys](https://openrouter.ai/keys)

**Important:** API keys and authentication data must never be committed to the repository.

OpenCode configuration and data are persisted locally through Docker volumes.

## Working with game repositories

Game repositories must be placed inside the `workspace/` directory.

For example:

```text
workspace/
├── GorillaZ/
│   ├── src/
│   ├── public/
│   ├── assets/
│   └── ...
│
└── AnotherGame/
    └── ...
```

This allows GameDevAgent to work with different projects without coupling its own source code to any particular game.

## Running tests

The project currently includes unit tests for the OpenCode integration.

Run them with:

```bash
docker compose run --rm gamedev-agent \
    python -m unittest discover -s /app/tests -v
```

## Security and persistence

The following directories are local and must not be committed:

| Directory | Purpose |
|---|---|
| `data/opencode-config/` | OpenCode configuration |
| `data/opencode-data/` | Authentication and persistent data |
| `data/opencode-cache/` | OpenCode cache |
| `workspace/` | External game repositories |

Each developer must configure their own AI provider credentials.

## Roadmap

- [x] Initial Docker infrastructure.
- [x] Python and LangGraph environment.
- [x] OpenCode installation and integration.
- [x] Initial OpenCode adapter.
- [x] Initial adapter unit tests.
- [ ] Configure and validate free AI providers.
- [ ] First real OpenCode execution against a game repository.
- [ ] Initial LangGraph workflow.
- [ ] Game development agent.
- [ ] Automated code auditing.
- [ ] Automated testing workflows.
- [ ] Stabilization workflow.
- [ ] Technical documentation generation.

## Project status

<kbd>Early development</kbd>

GameDevAgent is under active development. Its initial infrastructure and OpenCode adapter are in place, while autonomous development workflows are still being designed and implemented.

## License

To be defined.