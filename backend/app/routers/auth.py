from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.auth import create_access_token, get_current_user, hash_password, verify_password
from app.database import get_db
from app.models import Employee, Engineer
from app.schemas import EmployeeRegister, LoginRequest, TokenResponse, UserProfile

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", status_code=status.HTTP_201_CREATED)
def register_employee(payload: EmployeeRegister, db: Session = Depends(get_db)) -> dict:
    """Register a new Employee account (Support Engineers are provisioned separately)."""
    existing_email = (
        db.query(Employee).filter(Employee.email == payload.email).first()
        or db.query(Engineer).filter(Engineer.email == payload.email).first()
    )
    if existing_email:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        )

    existing_id = (
        db.query(Employee).filter(Employee.employee_id == payload.employee_id).first()
    )
    if existing_id:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Employee ID {payload.employee_id} is already registered.",
        )

    employee = Employee(
        employee_id=payload.employee_id.strip(),
        name=payload.name.strip(),
        email=payload.email.lower(),
        department=payload.department.strip(),
        password_hash=hash_password(payload.password),
    )
    db.add(employee)
    db.commit()
    db.refresh(employee)

    return {
        "message": "Registration successful.",
        "employee_id": employee.employee_id,
        "name": employee.name,
        "email": employee.email,
        "department": employee.department,
        "role": "Employee",
    }


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> TokenResponse:
    """Authenticate an Employee or Support Engineer and issue a JWT access token."""
    email = payload.email.lower()
    employee = db.query(Employee).filter(Employee.email == email).first()
    if employee and verify_password(payload.password, employee.password_hash):
        user = UserProfile(
            user_id=employee.employee_id,
            name=employee.name,
            email=employee.email,
            role="Employee",
            department=employee.department,
        )
        token = create_access_token({"sub": employee.employee_id, "role": "Employee"})
        return TokenResponse(access_token=token, role="Employee", user=user)

    engineer = db.query(Engineer).filter(Engineer.email == email).first()
    if engineer and verify_password(payload.password, engineer.password_hash):
        user = UserProfile(
            user_id=engineer.engineer_id,
            name=engineer.name,
            email=engineer.email,
            role="Engineer",
            specialization=engineer.specialization,
        )
        token = create_access_token({"sub": engineer.engineer_id, "role": "Engineer"})
        return TokenResponse(access_token=token, role="Engineer", user=user)

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid email or password.",
    )


@router.get("/me", response_model=UserProfile)
def get_me(current_user: UserProfile = Depends(get_current_user)) -> UserProfile:
    """Return the currently authenticated user's profile."""
    return current_user
