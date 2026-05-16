from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.repositories.department import DepartmentRepository
from app.repositories.employee import EmployeeRepository
from app.services.department import DepartmentService
from app.services.employee import EmployeeService


def get_department_service(db: Session = Depends(get_db)) -> DepartmentService:
    """Create department service for request."""

    department_repo = DepartmentRepository(db)
    employee_repo = EmployeeRepository(db)

    return DepartmentService(
        department_repo=department_repo,
        employee_repo=employee_repo,
    )


def get_employee_service(db: Session = Depends(get_db)) -> EmployeeService:
    """Create employee service for request."""

    employee_repo = EmployeeRepository(db)
    department_repo = DepartmentRepository(db)

    return EmployeeService(
        employee_repo=employee_repo,
        department_repo=department_repo,
    )
