from fastapi import HTTPException, status

from app.models.employee import Employee
from app.repositories.department import DepartmentRepository
from app.repositories.employee import EmployeeRepository
from app.schemas.employee import EmployeeCreate


class EmployeeService:
    """Service for employee business logic."""

    def __init__(
        self,
        employee_repo: EmployeeRepository,
        department_repo: DepartmentRepository,
    ):
        self.employee_repo = employee_repo
        self.department_repo = department_repo

    def create_employee(
        self,
        department_id: int,
        payload: EmployeeCreate,
    ) -> Employee:
        """Create employee inside existing department."""

        department = self.department_repo.get_by_id(department_id)

        if department is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Department not found.",
            )

        employee = Employee(
            department_id=department_id,
            full_name=payload.full_name,
            position=payload.position,
            hired_at=payload.hired_at,
        )

        return self.employee_repo.create(employee)
