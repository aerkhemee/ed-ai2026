from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..database import get_db
from ..dependencies import get_current_user
from ..models import CareerGoal, Department, HealthEntry, Task, User
from ..schemas import (CareerGoalCreate, CareerGoalResponse, HealthEntryCreate, HealthEntryResponse,
                       TaskCreate, TaskResponse, TaskUpdate, DepartmentCreate, DepartmentResponse,
                       UserCreate, UserResponse)
from ..security import hash_password

router = APIRouter(prefix="/api/v1", tags=["organization workspace"])

def require_admin(user: User):
    if user.role != "admin":
        raise HTTPException(status_code=403, detail="Администратор эрх шаардлагатай.")

@router.get("/organization/departments", response_model=list[DepartmentResponse])
def list_departments(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return list(db.scalars(select(Department).order_by(Department.name)))

@router.post("/organization/departments", response_model=DepartmentResponse, status_code=201)
def create_department(payload: DepartmentCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    require_admin(user)
    if db.scalar(select(Department).where(Department.name == payload.name)):
        raise HTTPException(status_code=409, detail="Хэлтэс бүртгэлтэй байна.")
    item = Department(**payload.model_dump())
    db.add(item); db.commit(); db.refresh(item)
    return item

@router.get("/organization/users", response_model=list[UserResponse])
def list_users(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    require_admin(user)
    return list(db.scalars(select(User).order_by(User.full_name)))

@router.post("/organization/users", response_model=UserResponse, status_code=201)
def create_user(payload: UserCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    require_admin(user)
    email = payload.email.lower()
    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(status_code=409, detail="Энэ имэйл бүртгэлтэй байна.")
    if payload.role not in {"admin", "manager", "member"}:
        raise HTTPException(status_code=422, detail="role нь admin, manager, member-ийн аль нэг байна.")
    item = User(email=email, full_name=payload.full_name.strip(), hashed_password=hash_password(payload.password),
                role=payload.role, department_id=payload.department_id, manager_id=payload.manager_id)
    db.add(item); db.commit(); db.refresh(item)
    return item

@router.get("/tasks", response_model=list[TaskResponse])
def list_tasks(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    query = select(Task).order_by(Task.created_at.desc())
    if user.role != "admin":
        query = query.where(Task.owner_id == user.id)
    return list(db.scalars(query))

@router.post("/tasks", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
def create_task(payload: TaskCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    task = Task(**payload.model_dump(), owner_id=user.id)
    db.add(task); db.commit(); db.refresh(task)
    return task

@router.patch("/tasks/{task_id}", response_model=TaskResponse)
def update_task(task_id: int, payload: TaskUpdate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    task = db.get(Task, task_id)
    if task is None or (user.role != "admin" and task.owner_id != user.id):
        raise HTTPException(status_code=404, detail="Ажил олдсонгүй.")
    changes = payload.model_dump(exclude_unset=True)
    if "progress" in changes and changes["progress"] is not None:
        if changes["progress"] == 100:
            changes.setdefault("status", "Дууссан")
        elif changes["progress"] > 0:
            changes.setdefault("status", "Хийгдэж байна")
    if changes.get("status") == "Дууссан":
        changes["progress"] = 100
        changes["completed_at"] = datetime.now(timezone.utc)
    elif changes.get("status") and changes["status"] != "Дууссан":
        changes["completed_at"] = None
    for key, value in changes.items():
        setattr(task, key, value)
    db.commit(); db.refresh(task)
    return task

@router.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    task = db.get(Task, task_id)
    if task is None or (user.role != "admin" and task.owner_id != user.id):
        raise HTTPException(status_code=404, detail="Ажил олдсонгүй.")
    db.delete(task); db.commit()

@router.post("/health-entries", response_model=HealthEntryResponse, status_code=status.HTTP_201_CREATED)
def create_health_entry(payload: HealthEntryCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    entry = HealthEntry(**payload.model_dump(), owner_id=user.id)
    db.add(entry); db.commit(); db.refresh(entry); return entry

@router.get("/health-entries", response_model=list[HealthEntryResponse])
def list_health_entries(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return list(db.scalars(select(HealthEntry).where(HealthEntry.owner_id == user.id).order_by(HealthEntry.created_at.desc()).limit(100)))

@router.get("/career-goals", response_model=list[CareerGoalResponse])
def list_career_goals(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return list(db.scalars(select(CareerGoal).where(CareerGoal.owner_id == user.id).order_by(CareerGoal.created_at.desc())))

@router.post("/career-goals", response_model=CareerGoalResponse, status_code=status.HTTP_201_CREATED)
def create_career_goal(payload: CareerGoalCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    goal = CareerGoal(**payload.model_dump(), owner_id=user.id)
    db.add(goal); db.commit(); db.refresh(goal); return goal
