# MyTeam

A local-first multi-agent AI software engineering coordination platform.

## Vision

MyTeam coordinates multiple AI coding agents through a shared system for task management, architecture planning, implementation reports, code reviews, and human approvals.

## AI Team

- ChatGPT: Project management and technical coordination.
- Claude: Senior software engineer and independent code reviewer.
- Continue + Ollama: Local IDE-based implementation agent.
- Project Owner: Human decision-maker with final approval authority.

## Technology Stack

- Python 3.12
- FastAPI
- Model Context Protocol (MCP)
- SQLite
- Pydantic
- Ollama
- Continue
- GitHub

## Architecture

MyTeam follows a local-first modular monolith architecture.

The coordination backend will expose a REST API and MCP interface backed by a shared SQLite database.

## Development Status

Currently in initial project setup.

No production implementation is available yet.

## Development Principles

- Local-first and free-first development.
- Human approval for important operations.
- One implementation owner per task.
- Persistent task and agent communication history.
- Explicit permissions and bounded tool execution.
- No automatic code merging.
- No unrestricted shell access for AI agents.
