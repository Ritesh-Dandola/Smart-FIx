from datetime import datetime
from enum import Enum
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class AssetType(str, Enum):
    LAPTOP = "Laptop"
    DESKTOP = "Desktop"
    MONITOR = "Monitor"
    PRINTER = "Printer"
    NETWORKING = "Networking"


class Priority(str, Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"
    CRITICAL = "Critical"


class RequestStatus(str, Enum):
    OPEN = "Open"
    ASSIGNED = "Assigned"
    IN_PROGRESS = "In Progress"
    RESOLVED = "Resolved"
    CLOSED = "Closed"


class EmployeeRegister(BaseModel):
    employee_id: str = Field(..., min_length=3, max_length=20)
    name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    department: str = Field(..., min_length=2, max_length=100)
    password: str = Field(..., min_length=6, max_length=100)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1)


class UserProfile(BaseModel):
    user_id: str
    name: str
    email: EmailStr
    role: Literal["Employee", "Engineer"]
    department: str | None = None
    specialization: str | None = None


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "Bearer"
    role: Literal["Employee", "Engineer"]
    user: UserProfile


class EmployeeOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    employee_id: str
    name: str
    email: EmailStr
    department: str
    created_at: datetime


class EngineerOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    engineer_id: str
    name: str
    email: EmailStr
    specialization: str
    created_at: datetime


class ServiceRequestCreate(BaseModel):
    asset_type: AssetType
    asset_id: str = Field(..., min_length=2, max_length=30)
    title: str = Field(..., min_length=5, max_length=100)
    description: str = Field(..., min_length=10, max_length=500)
    priority: Priority


class ServiceRequestUpdate(BaseModel):
    asset_type: AssetType | None = None
    asset_id: str | None = Field(default=None, min_length=2, max_length=30)
    title: str | None = Field(default=None, min_length=5, max_length=100)
    description: str | None = Field(default=None, min_length=10, max_length=500)
    priority: Priority | None = None
    resolution_notes: str | None = Field(default=None, max_length=1000)


class StatusUpdateRequest(BaseModel):
    status: RequestStatus
    resolution_notes: str | None = Field(default=None, max_length=1000)


class AssignEngineerRequest(BaseModel):
    engineer_id: str = Field(..., min_length=3, max_length=20)


class CommentCreate(BaseModel):
    comment: str = Field(..., min_length=2, max_length=1000)


class CommentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    comment_id: int
    request_id: str
    author_id: str
    author_name: str
    author_role: str
    comment: str
    created_at: datetime


class ServiceRequestOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    request_id: str
    employee_id: str
    employee_name: str | None = None
    department: str | None = None
    asset_id: str
    asset_type: str | None = None
    engineer_id: str | None = None
    engineer_name: str | None = None
    title: str
    description: str
    priority: str
    status: str
    resolution_notes: str | None = None
    created_at: datetime
    resolved_at: datetime | None = None
    comments_count: int = 0


class PaginatedRequestsOut(BaseModel):
    total: int
    page: int
    limit: int
    total_pages: int
    items: list[ServiceRequestOut]


class RequestStatsOut(BaseModel):
    total: int
    open: int
    assigned: int
    in_progress: int
    resolved: int
    closed: int


class HealthResponse(BaseModel):
    application: str
    status: str
    database: str
    version: str
