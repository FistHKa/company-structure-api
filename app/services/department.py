from fastapi import HTTPException, status

from app.models.department import Department
from app.repositories.department import DepartmentRepository
from app.repositories.employee import EmployeeRepository
from app.schemas.department import (
    DepartmentCreate,
    DepartmentUpdate,
    DepartmentTreeResponse,
    DepartmentDetailResponse,
    DepartmentResponse,
)


class DepartmentService:
    """Service for department business logic."""

    def __init__(
        self,
        department_repo: DepartmentRepository,
        employee_repo: EmployeeRepository
    ):
        self.department_repo = department_repo
        self.employee_repo = employee_repo

    def create_department(self, payload: DepartmentCreate) -> Department:
        """Create a department with business validation."""

        if payload.parent_id is not None:
            parent = self.department_repo.get_by_id(payload.parent_id)

            if parent is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Parent department not found.",
                )
        existing_department = self.department_repo.get_by_name_and_parent(
            name=payload.name,
            parent_id=payload.parent_id,
        )

        if existing_department is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Department with this name already exists inside the selected parent.",
            )

        department = Department(
            name=payload.name,
            parent_id=payload.parent_id,
        )

        return self.department_repo.create(department)

    def get_department_by_id(self, department_id: int) -> Department:
        """Get department by ID or raise 404."""

        department = self.department_repo.get_by_id(department_id)

        if department is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Department not found.",
            )

        return department

    def update_department(
        self,
        department_id: int,
        payload: DepartmentUpdate,
    ) -> Department:
        """Update department with business validation."""

        department = self.get_department_by_id(department_id)

        update_data = payload.model_dump(exclude_unset=True)

        new_name = update_data.get("name", department.name)
        new_parent_id = update_data.get("parent_id", department.parent_id)

        if new_parent_id is not None:
            parent = self.department_repo.get_by_id(new_parent_id)

            if parent is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Parent department not found.",
                )

            if new_parent_id == department.id:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Department cannot be its own parent.",
                )

            if self._is_descendant(
                possible_descendant_id=new_parent_id,
                department_id=department.id,
            ):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Department cannot be moved inside its own subtree.",
                )

        existing_department = self.department_repo.get_by_name_and_parent(
            name=new_name,
            parent_id=new_parent_id,
        )

        if (
            existing_department is not None
            and existing_department.id != department.id
        ):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Department with this name already exists inside the selected parent.",
            )

        if "name" in update_data:
            department.name = update_data["name"]

        if "parent_id" in update_data:
            department.parent_id = update_data["parent_id"]

        return self.department_repository.update(department)

    def delete_department(
        self,
        department_id: int,
        mode: str = "cascade",
        reassign_to_department_id: int | None = None,
    ) -> None:
        """Delete department using cascade or reassign mode."""

        department = self.get_department_by_id(department_id)

        if mode == "cascade":
            self.department_repo.delete(department)
            return

        if mode != "reassign":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Mode must be either 'cascade' or 'reassign'.",
            )

        if reassign_to_department_id is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="reassign_to_department_id is required for reassign mode.",
            )

        if reassign_to_department_id == department.id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot reassign employees to the department being deleted.",
            )

        target_department = self.department_repo.get_by_id(
            reassign_to_department_id)

        if target_department is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Target department for reassignment not found.",
            )

        children = self.department_repo.get_children(department.id)

        for child in children:
            conflicting_department = (
                self.department_repo.get_by_name_and_parent(
                    name=child.name,
                    parent_id=department.parent_id,
                )
            )

            if (
                conflicting_department is not None
                and conflicting_department.id != child.id
            ):
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=(
                        "Cannot reassign child departments because a department "
                        "with the same name already exists in the target parent."
                    )
                )

        self.employee_repo.reassign_department(
            old_department_id=department.id,
            new_department_id=reassign_to_department_id,
        )

        self.department_repo.reassign_children_to_parent(
            old_parent_id=department.id,
            new_parent_id=department.parent_id,
        )

        self.department_repo.delete(department)

    def build_department_tree(
        self,
        department_id: int,
        depth: int = 1,
        include_employees: bool = True,
    ) -> DepartmentDetailResponse:
        """Build department details with employees and subtree."""

        department = self.get_department_by_id(department_id)

        employees = []

        if include_employees:
            employees = self.employee_repo.get_by_department_id(department.id)

        children = []

        if depth > 0:
            child_departments = self.department_repo.get_children(
                department.id)

            children = [
                self._build_tree_node(
                    department=child,
                    depth=depth - 1,
                    include_employees=include_employees,
                )
                for child in child_departments
            ]

        return DepartmentDetailResponse(
            department=DepartmentResponse.model_validate(department),
            employees=employees,
            children=children,
        )

    def _build_tree_node(
        self,
        department: Department,
        depth: int,
        include_employees: bool,
    ) -> DepartmentTreeResponse:
        """Build one tree node recursively."""

        employees = []

        if include_employees:
            employees = self.employee_repo.get_by_department_id(department.id)

        children = []

        if depth > 0:
            child_departments = self.department_repo.get_children(
                department.id)

            children = [
                self._build_tree_node(
                    department=child,
                    depth=depth - 1,
                    include_employees=include_employees,
                )
                for child in child_departments
            ]

        return DepartmentTreeResponse(
            id=department.id,
            name=department.name,
            parent_id=department.parent_id,
            created_at=department.created_at,
            employees=employees,
            children=children,
        )

    def _is_descendant(
        self,
        possible_descendant_id: int,
        department_id: int,
    ) -> bool:
        """Check whether possible_descendant_id is inside department subtree."""

        children = self.department_repo.get_children(department_id)

        for child in children:
            if child.id == possible_descendant_id:
                return True

            if self._is_descendant(
                possible_descendant_id=possible_descendant_id,
                department_id=child.id,
            ):
                return True

        return False
