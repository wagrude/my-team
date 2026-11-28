# MyTeam Security Policy

**Version:** 0.1.0  
**Status:** Initial Security Policy

## 1. Security Objectives

MyTeam is a local-first, human-supervised multi-agent engineering platform.

Security priorities:
- Protect the owner's machine and project files.
- Prevent unauthorized agent actions.
- Protect credentials and private data.
- Keep the owner in control of sensitive operations.
- Maintain traceability of agent activity.

## 2. Network Security

- Bind local services to `127.0.0.1` by default.
- Do not expose FastAPI or MCP endpoints publicly without authentication.
- Never expose the Ollama service directly to the internet.
- Remote connectivity must use an authenticated and encrypted connection.
- Remote access is disabled in the initial development phase.

## 3. Agent Permissions

- Agents receive only the permissions required for their assigned tasks.
- Agents must not execute unrestricted shell commands through MCP.
- Agents must not modify files outside their authorized workspace.
- Agents must not access secrets unless explicitly required and authorized.
- Agent actions must be recorded where practical.

## 4. Human Approval

The project owner retains final authority over:
- Architecture decisions.
- Permission changes.
- Sensitive operations.
- Git merges.
- External deployments.

No agent may independently merge code into the main branch.

## 5. Credential Management

- Store credentials in environment variables.
- Never commit `.env` files, API keys, tokens, passwords or private keys.
- Keep `.env.example` limited to placeholder values.
- Rotate credentials if accidental exposure occurs.

## 6. Git Security

- Use feature branches for implementation.
- Do not allow agents to push directly to `main`.
- Review changes before merging.
- Run tests and quality checks before accepting changes.
- Do not commit generated databases, local model files or credentials.

## 7. Data Protection

- Store initial coordination data locally in SQLite.
- Do not transmit project data to external services without authorization.
- Avoid storing unnecessary sensitive information.
- Keep database backups under the owner's control.

## 8. Vulnerability Reporting

Report suspected vulnerabilities privately to the project owner.

Do not publish credentials, exploit details or private project data in public issues.

## 9. Current Security Limitations

This document describes intended security requirements, not proof that every control is implemented.

Authentication, authorization, audit logging and remote access security must be implemented and tested before enabling remote agent connectivity.
