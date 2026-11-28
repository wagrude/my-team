import sqlite3
from typing import Any

from fastapi import APIRouter, HTTPException, Request, Response, status

from myteam.api.schemas import (
    AgentCreate,
    AgentResponse,
    AgentUpdate,
    ProjectCreate,
    ProjectResponse,
    ProjectUpdate,
    TaskCreate,
    TaskResponse,
    TaskUpdate,
)
from myteam.database.connection import get_connection

router = APIRouter()


def database(request: Request) -> Any:
    return get_connection(request.app.state.database_path)


@router.get("/health", tags=["System"])
def health_check(request: Request) -> dict[str, str]:
    with database(request) as connection:
        connection.execute("SELECT 1").fetchone()

    return {
        "status": "ok",
        "service": "myteam",
        "database": "connected",
    }


@router.post(
    "/api/v1/projects",
    response_model=ProjectResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Projects"],
)
def create_project(payload: ProjectCreate, request: Request) -> Any:
    with database(request) as connection:
        cursor = connection.execute(
            "INSERT INTO projects (name, description) VALUES (?, ?)",
            (payload.name, payload.description),
        )
        project = connection.execute(
            "SELECT * FROM projects WHERE id = ?",
            (cursor.lastrowid,),
        ).fetchone()

    return dict(project)


@router.get(
    "/api/v1/projects",
    response_model=list[ProjectResponse],
    tags=["Projects"],
)
def list_projects(request: Request) -> Any:
    with database(request) as connection:
        projects = connection.execute(
            "SELECT * FROM projects ORDER BY id DESC"
        ).fetchall()

    return [dict(project) for project in projects]


@router.get(
    "/api/v1/projects/{project_id}",
    response_model=ProjectResponse,
    tags=["Projects"],
)
def get_project(project_id: int, request: Request) -> Any:
    with database(request) as connection:
        project = connection.execute(
            "SELECT * FROM projects WHERE id = ?",
            (project_id,),
        ).fetchone()

    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")

    return dict(project)


@router.patch(
    "/api/v1/projects/{project_id}",
    response_model=ProjectResponse,
    tags=["Projects"],
)
def update_project(project_id: int, payload: ProjectUpdate, request: Request) -> Any:
    updates = payload.model_dump(exclude_unset=True)

    if not updates:
        raise HTTPException(status_code=400, detail="No fields provided")

    if any(value is None for value in updates.values()):
        raise HTTPException(status_code=422, detail="Fields cannot be null")

    with database(request) as connection:
        project = connection.execute(
            "SELECT * FROM projects WHERE id = ?",
            (project_id,),
        ).fetchone()

        if project is None:
            raise HTTPException(status_code=404, detail="Project not found")

        columns = ", ".join(f"{column} = ?" for column in updates)
        values = list(updates.values()) + [project_id]

        connection.execute(
            f"UPDATE projects SET {columns} WHERE id = ?",
            values,
        )

        updated = connection.execute(
            "SELECT * FROM projects WHERE id = ?",
            (project_id,),
        ).fetchone()

    return dict(updated)


@router.delete(
    "/api/v1/projects/{project_id}",
    response_model=None,
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Projects"],
)
def delete_project(project_id: int, request: Request) -> Any:
    try:
        with database(request) as connection:
            cursor = connection.execute(
                "DELETE FROM projects WHERE id = ?",
                (project_id,),
            )

            if cursor.rowcount == 0:
                raise HTTPException(status_code=404, detail="Project not found")

    except sqlite3.IntegrityError:
        raise HTTPException(
            status_code=409,
            detail="Project contains tasks and cannot be deleted",
        ) from None

    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post(
    "/api/v1/projects/{project_id}/tasks",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Tasks"],
)
def create_task(project_id: int, payload: TaskCreate, request: Request) -> Any:
    with database(request) as connection:
        project = connection.execute(
            "SELECT id FROM projects WHERE id = ?",
            (project_id,),
        ).fetchone()

        if project is None:
            raise HTTPException(status_code=404, detail="Project not found")

        cursor = connection.execute(
            """
            INSERT INTO tasks (project_id, title, description, priority)
            VALUES (?, ?, ?, ?)
            """,
            (project_id, payload.title, payload.description, payload.priority),
        )

        task = connection.execute(
            "SELECT * FROM tasks WHERE id = ?",
            (cursor.lastrowid,),
        ).fetchone()

    return dict(task)


@router.get(
    "/api/v1/projects/{project_id}/tasks",
    response_model=list[TaskResponse],
    tags=["Tasks"],
)
def list_project_tasks(project_id: int, request: Request) -> Any:
    with database(request) as connection:
        project = connection.execute(
            "SELECT id FROM projects WHERE id = ?",
            (project_id,),
        ).fetchone()

        if project is None:
            raise HTTPException(status_code=404, detail="Project not found")

        tasks = connection.execute(
            "SELECT * FROM tasks WHERE project_id = ? ORDER BY id DESC",
            (project_id,),
        ).fetchall()

    return [dict(task) for task in tasks]


@router.get(
    "/api/v1/tasks/{task_id}",
    response_model=TaskResponse,
    tags=["Tasks"],
)
def get_task(task_id: int, request: Request) -> Any:
    with database(request) as connection:
        task = connection.execute(
            "SELECT * FROM tasks WHERE id = ?",
            (task_id,),
        ).fetchone()

    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")

    return dict(task)


@router.patch(
    "/api/v1/tasks/{task_id}",
    response_model=TaskResponse,
    tags=["Tasks"],
)
def update_task(task_id: int, payload: TaskUpdate, request: Request) -> Any:
    updates = payload.model_dump(exclude_unset=True)

    if not updates:
        raise HTTPException(status_code=400, detail="No fields provided")

    if any(value is None for value in updates.values()):
        raise HTTPException(status_code=422, detail="Fields cannot be null")

    with database(request) as connection:
        task = connection.execute(
            "SELECT id FROM tasks WHERE id = ?",
            (task_id,),
        ).fetchone()

        if task is None:
            raise HTTPException(status_code=404, detail="Task not found")

        columns = ", ".join(f"{column} = ?" for column in updates)
        values = list(updates.values()) + [task_id]

        connection.execute(
            f"""
            UPDATE tasks
            SET {columns}, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            values,
        )

        updated = connection.execute(
            "SELECT * FROM tasks WHERE id = ?",
            (task_id,),
        ).fetchone()

    return dict(updated)


@router.delete(
    "/api/v1/tasks/{task_id}",
    response_model=None,
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Tasks"],
)
def delete_task(task_id: int, request: Request) -> Any:
    with database(request) as connection:
        cursor = connection.execute(
            "DELETE FROM tasks WHERE id = ?",
            (task_id,),
        )

        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Task not found")

    return Response(status_code=status.HTTP_204_NO_CONTENT)


# Agent Management


@router.post(
    "/api/v1/agents",
    response_model=AgentResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Agents"],
)
def create_agent(payload: AgentCreate, request: Request) -> Any:
    try:
        with database(request) as connection:
            cursor = connection.execute(
                "INSERT INTO agents (name, role) VALUES (?, ?)",
                (payload.name, payload.role),
            )
            agent = connection.execute(
                "SELECT * FROM agents WHERE id = ?",
                (cursor.lastrowid,),
            ).fetchone()
    except sqlite3.IntegrityError:
        raise HTTPException(
            status_code=409,
            detail="An agent with this name already exists",
        ) from None

    return dict(agent)


@router.get(
    "/api/v1/agents",
    response_model=list[AgentResponse],
    tags=["Agents"],
)
def list_agents(request: Request) -> Any:
    with database(request) as connection:
        agents = connection.execute(
            "SELECT * FROM agents ORDER BY id DESC"
        ).fetchall()

    return [dict(agent) for agent in agents]


@router.get(
    "/api/v1/agents/{agent_id}",
    response_model=AgentResponse,
    tags=["Agents"],
)
def get_agent(agent_id: int, request: Request) -> Any:
    with database(request) as connection:
        agent = connection.execute(
            "SELECT * FROM agents WHERE id = ?",
            (agent_id,),
        ).fetchone()

    if agent is None:
        raise HTTPException(status_code=404, detail="Agent not found")

    return dict(agent)


@router.patch(
    "/api/v1/agents/{agent_id}",
    response_model=AgentResponse,
    tags=["Agents"],
)
def update_agent(
    agent_id: int,
    payload: AgentUpdate,
    request: Request,
) -> Any:
    updates = payload.model_dump(exclude_unset=True)

    if not updates:
        raise HTTPException(status_code=400, detail="No fields provided")

    if any(value is None for value in updates.values()):
        raise HTTPException(status_code=422, detail="Fields cannot be null")

    try:
        with database(request) as connection:
            agent = connection.execute(
                "SELECT * FROM agents WHERE id = ?",
                (agent_id,),
            ).fetchone()

            if agent is None:
                raise HTTPException(status_code=404, detail="Agent not found")

            columns = ", ".join(f"{column} = ?" for column in updates)
            values = list(updates.values()) + [agent_id]

            connection.execute(
                f"UPDATE agents SET {columns} WHERE id = ?",
                values,
            )

            updated = connection.execute(
                "SELECT * FROM agents WHERE id = ?",
                (agent_id,),
            ).fetchone()
    except sqlite3.IntegrityError:
        raise HTTPException(
            status_code=409,
            detail="An agent with this name already exists",
        ) from None

    return dict(updated)


@router.delete(
    "/api/v1/agents/{agent_id}",
    response_model=None,
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Agents"],
)
def delete_agent(agent_id: int, request: Request) -> Any:
    try:
        with database(request) as connection:
            cursor = connection.execute(
                "DELETE FROM agents WHERE id = ?",
                (agent_id,),
            )

            if cursor.rowcount == 0:
                raise HTTPException(status_code=404, detail="Agent not found")
    except sqlite3.IntegrityError:
        raise HTTPException(
            status_code=409,
            detail="Agent is assigned to tasks and cannot be deleted",
        ) from None

    return Response(status_code=status.HTTP_204_NO_CONTENT)
