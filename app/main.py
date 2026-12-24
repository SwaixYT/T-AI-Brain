from contextlib import asynccontextmanager
from datetime import datetime, timezone

from fastapi import Depends, FastAPI, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db, init_db
from app.models import Approval, ApprovalStatus, Task, TaskStatus
from app.queue import get_queue
from app.schemas import ApprovalCreate, ApprovalDecision, ApprovalRead, TaskCreate, TaskRead
from app.security import require_api_key


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="T-AI API",
    description="Secure control API for the T-AI autonomous assistant.",
    version="0.1.0",
    lifespan=lifespan,
)


@app.get("/health")
def health():
    return {"status": "ok", "service": "t-ai-api"}


@app.post("/tasks", response_model=TaskRead, status_code=status.HTTP_202_ACCEPTED, dependencies=[Depends(require_api_key)])
def create_task(payload: TaskCreate, db: Session = Depends(get_db)):
    task = Task(title=payload.title, instruction=payload.instruction, status=TaskStatus.queued.value)
    db.add(task)
    db.commit()
    db.refresh(task)

    try:
        get_queue().enqueue("app.worker.process_task", task.id, job_timeout=900)
    except Exception as exc:
        task.status = TaskStatus.failed.value
        task.error = f"Could not enqueue task. Check Redis configuration: {exc}"[:4000]
        db.commit()
        raise HTTPException(status_code=503, detail="Task queue unavailable; task was not scheduled.") from exc

    return task


@app.get("/tasks", response_model=list[TaskRead], dependencies=[Depends(require_api_key)])
def list_tasks(limit: int = 50, db: Session = Depends(get_db)):
    limit = max(1, min(limit, 100))
    return list(db.scalars(select(Task).order_by(Task.created_at.desc()).limit(limit)))


@app.get("/tasks/{task_id}", response_model=TaskRead, dependencies=[Depends(require_api_key)])
def get_task(task_id: str, db: Session = Depends(get_db)):
    task = db.get(Task, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@app.post("/approvals", response_model=ApprovalRead, status_code=status.HTTP_201_CREATED, dependencies=[Depends(require_api_key)])
def create_approval(payload: ApprovalCreate, db: Session = Depends(get_db)):
    approval = Approval(action=payload.action, details=payload.details)
    db.add(approval)
    db.commit()
    db.refresh(approval)
    return approval


@app.get("/approvals", response_model=list[ApprovalRead], dependencies=[Depends(require_api_key)])
def list_approvals(db: Session = Depends(get_db)):
    return list(db.scalars(select(Approval).order_by(Approval.created_at.desc()).limit(100)))


@app.post("/approvals/{approval_id}/approve", response_model=ApprovalRead, dependencies=[Depends(require_api_key)])
def approve(approval_id: str, payload: ApprovalDecision, db: Session = Depends(get_db)):
    approval = db.get(Approval, approval_id)
    if approval is None:
        raise HTTPException(status_code=404, detail="Approval not found")
    if approval.status != ApprovalStatus.pending.value:
        raise HTTPException(status_code=409, detail="This approval has already been decided")
    approval.status = ApprovalStatus.approved.value
    approval.decision_note = payload.note
    approval.decided_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(approval)
    return approval


@app.post("/approvals/{approval_id}/reject", response_model=ApprovalRead, dependencies=[Depends(require_api_key)])
def reject(approval_id: str, payload: ApprovalDecision, db: Session = Depends(get_db)):
    approval = db.get(Approval, approval_id)
    if approval is None:
        raise HTTPException(status_code=404, detail="Approval not found")
    if approval.status != ApprovalStatus.pending.value:
        raise HTTPException(status_code=409, detail="This approval has already been decided")
    approval.status = ApprovalStatus.rejected.value
    approval.decision_note = payload.note
    approval.decided_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(approval)
    return approval
