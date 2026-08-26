from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_admin
from app.db.session import get_db
from app.models.department import Department
from app.schemas.department import DepartmentCreate, DepartmentRead, DepartmentUpdate

router = APIRouter(prefix="/departments", tags=["departments"])


@router.post("", response_model=DepartmentRead, status_code=201, dependencies=[Depends(require_admin)])
def create_department(payload: DepartmentCreate, db: Session = Depends(get_db)):
    if db.query(Department).filter_by(name=payload.name).first():
        raise HTTPException(status_code=409, detail="Department already exists")

    department = Department(name=payload.name, slack_webhook_url=payload.slack_webhook_url)
    db.add(department)
    db.commit()
    db.refresh(department)
    return department


@router.get("", response_model=list[DepartmentRead], dependencies=[Depends(get_current_user)])
def list_departments(db: Session = Depends(get_db)):
    return db.query(Department).order_by(Department.name).all()


@router.patch("/{department_id}", response_model=DepartmentRead, dependencies=[Depends(require_admin)])
def update_department(department_id: int, payload: DepartmentUpdate, db: Session = Depends(get_db)):
    department = db.get(Department, department_id)
    if not department:
        raise HTTPException(status_code=404, detail="Department not found")

    if payload.name is not None:
        department.name = payload.name
    if payload.slack_webhook_url is not None:
        department.slack_webhook_url = payload.slack_webhook_url

    db.commit()
    db.refresh(department)
    return department
