from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

ProjectStatus = Literal["active", "archived"]
TaskStatus = Literal[
    "pending",
    "planned",
    "approved",
    "in_progress",
    "review",
    "completed",
    "blocked",
    "cancelled",
]
TaskPriority = Literal["low", "medium", "high", "critical"]


class ProjectCreate(BaseModel):
    name: str = Field(min_length=1, max_length=150)
    description: str = Field(default="", max_length=2000)


class ProjectUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=150)
    description: str | None = Field(default=None, max_length=2000)
    status: ProjectStatus | None = None


class ProjectResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str
    status: ProjectStatus
    created_at: str


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str = Field(default="", max_length=5000)
    priority: TaskPriority = "medium"


class TaskUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=5000)
    status: TaskStatus | None = None
    priority: TaskPriority | None = None


class TaskResponse(BaseModel):
    id: int
    project_id: int
    title: str
    description: str
    status: TaskStatus
    priority: TaskPriority
    assigned_agent_id: int | None
    created_at: str
    updated_at: str


AgentRole = Literal["project_manager", "architect", "developer", "reviewer"]
AgentStatus = Literal["active", "inactive"]


class AgentCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    role: AgentRole


class AgentUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    role: AgentRole | None = None
    status: AgentStatus | None = None


class AgentResponse(BaseModel):
    id: int
    name: str
    role: AgentRole
    status: AgentStatus
    created_at: str
