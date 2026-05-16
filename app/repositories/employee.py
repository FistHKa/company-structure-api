from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.models.employee import Employee


class EmployeeRepository:
    """Repository for employee database operations."""

    def __init__(self, db: Session):
        self.db = db

    def create(self, employee: Employee) -> Employee:
        """Create a new employee."""

        self.db.add(employee)
        self.db.commit()
        self.db.refresh(employee)

        return employee

    def get_by_id(self, employee_id: int) -> Employee | None:
        """Get employee by ID."""

        stmt = (
            select(Employee)
            .where(Employee.id == employee_id)
        )

        result = self.db.execute(stmt)

        return result.scalar_one_or_none()

    def get_by_department_id(self, department_id: int) -> list[Employee]:
        """Get employees by department ID."""

        stmt = (
            select(Employee)
            .where(Employee.department_id == department_id)
            .order_by(Employee.created_at)
        )

        result = self.db.execute(stmt)

        return list(result.scalars().all())

    def update(self, employee: Employee) -> Employee:
        """Save employee changes."""

        self.db.commit()
        self.db.refresh(employee)

        return employee

    def delete(self, employee: Employee) -> None:
        """Delete employee."""

        self.db.delete(employee)
        self.db.commit()

    def reassign_department(
        self,
        old_department_id: int,
        new_department_id: int,
    ) -> None:
        """Move employees from one department to another."""

        stmt = (
            update(Employee)
            .where(Employee.department_id == old_department_id)
            .values(department_id=new_department_id)
        )

        self.db.execute(stmt)
