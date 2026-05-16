from typing import Literal
from fastapi import APIRouter, Depends, Query, Response, status

from app.api.dependencies import (
    get_department_service,
    get_employee_service,
)
from app.schemas.department import (
    DepartmentCreate,
    DepartmentResponse,
    DepartmentUpdate,
    DepartmentDetailResponse,
)
from app.schemas.employee import EmployeeCreate, EmployeeResponse
from app.services.department import DepartmentService
from app.services.employee import EmployeeService

router = APIRouter(
    prefix="/departments",
    tags=["Departments"],
)


@router.post(
    "/",
    response_model=DepartmentResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_department(
    payload: DepartmentCreate,
    department_service: DepartmentService = Depends(get_department_service),
):
    """Create a new department."""

    return department_service.create_department(payload)


@router.post(
    "/{department_id}/employees/",
    response_model=EmployeeResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_employee(
    department_id: int,
    payload: EmployeeCreate,
    employee_service: EmployeeService = Depends(get_employee_service),
):
    """Create an employee inside department."""

    return employee_service.create_employee(
        department_id=department_id,
        payload=payload,
    )


@router.get(
    "/{department_id}",
    response_model=DepartmentDetailResponse,
)
def get_department(
    department_id: int,
    depth: int = Query(default=1, ge=0, le=5),
    include_employees: bool = Query(default=True),
    department_service: DepartmentService = Depends(get_department_service),
):
    """Get department with employees and subtree."""

    return department_service.build_department_tree(
        department_id=department_id,
        depth=depth,
        include_employees=include_employees,
    )


@router.patch(
    "/{department_id}",
    response_model=DepartmentResponse,
)
def update_department(
    department_id: int,
    payload: DepartmentUpdate,
    department_service: DepartmentService = Depends(get_department_service),
):
    """Update department."""

    return department_service.update_department(
        department_id=department_id,
        payload=payload,
    )


@router.delete(
    "/{department_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_department(
    department_id: int,
    mode: Literal["cascade", "reassign"] = Query(default="cascade"),
    reassign_to_department_id: int | None = Query(default=None),
    department_service: DepartmentService = Depends(get_department_service),
):
    """Delete department using cascade or reassign mode."""

    department_service.delete_department(
        department_id=department_id,
        mode=mode,
        reassign_to_department_id=reassign_to_department_id,
    )

    return Response(status_code=status.HTTP_204_NO_CONTENT)
