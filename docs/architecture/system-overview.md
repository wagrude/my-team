# MyTeam — System Architecture

**Status:** Initial Architecture  
**Version:** 0.1.0  
**Architecture:** Local-first Modular Monolith  
**Language:** Python 3.12

## 1. Purpose

MyTeam is a local-first, human-supervised multi-agent software engineering coordination platform.

It connects ChatGPT, Claude and Continue + Ollama through a shared coordination server.

The system manages:
- Projects and tasks
- Agent identities and assignments
- Architecture plans
- Implementation reports
- Code reviews
- Approval workflows
- Persistent communication history

The project owner retains final authority over architecture, permissions and code merges.

## 2. Architecture Principles

- Local-first and free-first.
- Human approval for important actions.
- Modular monolith instead of microservices.
- SQLite as the initial persistent database.
- Official MCP SDK for agent communication.
- No unrestricted shell execution.
- No automatic code merges.
- No unauthenticated public API exposure.
- All local services bind to 127.0.0.1.

## 3. High-Level Architecture

- Owner → ChatGPT
- ChatGPT → FastAPI Application
- Claude → MCP Server
- Continue + Ollama → MCP Server
- FastAPI Application → Coordination Core
- MCP Server → Coordination Core
- Coordination Core → SQLite Database
- Continue + Claude → Git Repository

## 4. Main Components

### 4.1 FastAPI Application
- Hosts the REST API.
- Provides health and project-management endpoints.
- Integrates the MCP server.

### 4.2 MCP Server
- Uses the official MCP Python SDK.
- Exposes controlled tools and resources to agents.
- Uses Streamable HTTP transport.
- Shares coordination state with the REST API.

### 4.3 Coordination Core
- Manages projects and tasks.
- Tracks agent identities and assignments.
- Enforces task lifecycle and approval rules.
- Stores plans, reports and review findings.

### 4.4 SQLite Database
- Stores persistent project state.
- Stores tasks, agents, assignments and reports.
- Initial database location: data/myteam.db.

### 4.5 Agent Interfaces

**ChatGPT**
- Project planning
- Task creation and assignment
- Progress tracking
- Technical coordination

**Claude**
- Architecture planning
- Code review
- Review findings
- Technical recommendations

**Continue + Ollama**
- Workspace-level implementation
- Test execution
- Implementation reports
- Fixes based on review feedback

## 5. Initial API Surface

| Endpoint | Purpose |
|---|---|
| /health | Application health |
| /api/v1 | Versioned REST API |
| /mcp | MCP Streamable HTTP endpoint |

These are planned endpoints; implementation will follow in Phase 1.

## 6. Task Lifecycle

1. Task created.
2. Architecture or implementation plan submitted.
3. Owner reviews and approves the plan.
4. Developer agent retrieves the approved task.
5. Implementation is performed in a controlled Git branch.
6. Tests are executed.
7. Implementation report is submitted.
8. Reviewer agent reviews the changes.
9. Developer addresses review findings.
10. Owner gives final approval before merge.

## 7. Security Boundaries

- Bind local services to 127.0.0.1.
- Never expose the Ollama port publicly.
- Never expose an unauthenticated API.
- Store secrets in environment variables.
- Do not commit .env files or credentials.
- Do not permit arbitrary shell execution through MCP.
- Use bounded tools and explicit permissions.
- Require owner approval before merges.
- Remote access and tunnelling are out of scope for the initial phase.

## 8. Technology Stack

| Layer | Technology |
|---|---|
| Language | Python 3.12 |
| REST API | FastAPI |
| Agent communication | Official MCP Python SDK |
| Validation | Pydantic |
| Database | SQLite |
| Testing | Pytest |
| Linting | Ruff |
| Type checking | MyPy |
| Local LLM runtime | Ollama |
| Version control | Git and GitHub |

## 9. Out of Scope

- Microservices
- Kubernetes
- Redis
- Kafka
- Celery
- Paid LLM APIs
- Browser automation
- Unrestricted shell execution
- Automatic code merging

## 10. Development Phases

### Phase 0 — Foundation
- Repository setup
- Python environment
- Project structure
- Dependencies
- Tests and CI
- Architecture and security documentation

### Phase 1 — Coordination Backend
- FastAPI application
- MCP integration
- Health endpoint
- SQLite connection and schema
- Project and task storage
- Agent identity management

### Phase 2 — Agent Communication
- MCP tools and resources
- Task retrieval and updates
- Plan and report submission
- Shared coordination state

### Phase 3 — Continue Integration
- Local MCP connection
- Workspace implementation workflow
- Test and report submission

### Phase 4 — Claude Integration
- Secure remote MCP connectivity
- Architecture plan submission
- Code review workflow

## 11. MVP Success Criteria

- ChatGPT can create a project and task.
- Claude can submit an architecture plan.
- The owner can approve the plan.
- Continue can retrieve the approved task.
- Continue can implement and report results.
- Claude can review the implementation.
- Continue can address review findings.
- The owner retains final merge authority.
- All coordination state persists in SQLite.
