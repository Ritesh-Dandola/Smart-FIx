from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.auth import get_current_user, require_engineer
from app.database import get_db
from app.models import Employee, Engineer
from app.schemas import EmployeeOut, EngineerOut, UserProfile

router = APIRouter(tags=["Users"])


@router.get("/employees", response_model=list[EmployeeOut])
def list_employees(
    db: Session = Depends(get_db),
    _engineer: UserProfile = Depends(require_engineer),
) -> list[EmployeeOut]:
    """Retrieve all registered employees (Support Engineer only)."""
    employees = db.query(Employee).order_by(Employee.employee_id).all()
    return [EmployeeOut.model_validate(emp) for emp in employees]


@router.get("/engineers", response_model=list[EngineerOut])
def list_engineers(
    db: Session = Depends(get_db),
    _current_user: UserProfile = Depends(get_current_user),
) -> list[EngineerOut]:
    """Retrieve all support engineers."""
    engineers = db.query(Engineer).order_by(Engineer.engineer_id).all()
    return [EngineerOut.model_validate(eng) for eng in engineers]
