from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.models.department import Department


class DepartmentRepository:
    """Repository for department database operations."""

    def __init__(self, db: Session):
        self.db = db

    def create(self, department: Department) -> Department:
        """Create a new department."""

        self.db.add(department)
        self.db.commit()
        self.db.refresh(department)

        return department

    def get_by_id(self, department_id: int) -> Department | None:
        """Get department by ID."""

        stmt = (
            select(Department)
            .where(Department.id == department_id)
        )

        result = self.db.execute(stmt)

        return result.scalar_one_or_none()

    def get_by_name_and_parent(
        self,
        name: str,
        parent_id: int | None,
    ) -> Department | None:
        """Get department by name inside the same parent."""

        stmt = (
            select(Department)
            .where(Department.name == name)
            .where(Department.parent_id == parent_id)
        )

        result = self.db.execute(stmt)

        return result.scalar_one_or_none()

    def get_children(self, parent_id: int) -> list[Department]:
        """Get direct child departments."""

        stmt = (
            select(Department)
            .where(Department.parent_id == parent_id)
            .order_by(Department.name)
        )

        result = self.db.execute(stmt)

        return list(result.scalars().all())

    def update(self, department: Department) -> Department:
        """Save department changes."""

        self.db.commit()
        self.db.refresh(department)

        return department

    def delete(self, department: Department) -> None:
        """Delete department."""

        self.db.delete(department)
        self.db.commit()

    def reassign_children_to_parent(
        self,
        old_parent_id: int,
        new_parent_id: int,
    ) -> None:
        """Move child departments to another parent."""

        stmt = (
            update(Department)
            .where(Department.parent_id == old_parent_id)
            .values(parent_id=new_parent_id)
        )

        self.db.execute(stmt)
