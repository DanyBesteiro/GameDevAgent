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