from datetime import datetime
from pydantic import BaseModel, ConfigDict, EmailStr, Field

class RegisterRequest(BaseModel):
    email: EmailStr
    full_name: str = Field(min_length=2, max_length=160)
    password: str = Field(min_length=12, max_length=128)

class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int

class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: EmailStr
    full_name: str
    role: str
    department_id: int | None
    manager_id: int | None
    is_active: bool
    created_at: datetime

class UserCreate(RegisterRequest):
    role: str = "member"
    department_id: int | None = None
    manager_id: int | None = None

class DepartmentCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    description: str | None = Field(default=None, max_length=2000)
    manager_id: int | None = None

class DepartmentResponse(DepartmentCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime

class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=240)
    description: str | None = Field(default=None, max_length=12000)
    category: str = Field(default="Хувийн ажил", max_length=80)
    assigned_agent: str = Field(default="Гүйцэтгэх зохицуулагч", max_length=160)
    due_at: datetime | None = None

class TaskUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=240)
    description: str | None = Field(default=None, max_length=12000)
    category: str | None = Field(default=None, max_length=80)
    assigned_agent: str | None = Field(default=None, max_length=160)
    status: str | None = Field(default=None, max_length=40)
    progress: int | None = Field(default=None, ge=0, le=100)
    due_at: datetime | None = None
    elapsed_seconds: int | None = Field(default=None, ge=0)
    token_input: int | None = Field(default=None, ge=0)
    token_output: int | None = Field(default=None, ge=0)
    result: str | None = Field(default=None, max_length=30000)

class TaskResponse(TaskCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    status: str
    progress: int
    elapsed_seconds: int
    token_input: int
    token_output: int
    result: str | None
    owner_id: int
    created_at: datetime
    updated_at: datetime
    completed_at: datetime | None

class HealthEntryCreate(BaseModel):
    sleep_hours: float | None = Field(default=None, ge=0, le=24)
    water_glasses: int | None = Field(default=None, ge=0, le=50)
    steps: int | None = Field(default=None, ge=0, le=200000)
    mood: str | None = Field(default=None, max_length=40)
    note: str | None = Field(default=None, max_length=4000)

class HealthEntryResponse(HealthEntryCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime

class CareerGoalCreate(BaseModel):
    title: str = Field(min_length=1, max_length=240)
    description: str | None = Field(default=None, max_length=4000)

class CareerGoalResponse(CareerGoalCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    completed: bool
    created_at: datetime
