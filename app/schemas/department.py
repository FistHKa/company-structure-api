from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.schemas.employee import EmployeeResponse


class DepartmentCreate(BaseModel):
    """Schema for creating a department."""

    name: str = Field(
        min_length=1,
        max_length=200,
    )

    parent_id: Optional[int] = None

    @field_validator("name")
    @classmethod
    def trim_name(cls, value: str) -> str:
        """Trim department name and validate that it is not empty."""

        value = value.strip()

        if not value:
            raise ValueError("Department name must not be empty.")

        return value


class DepartmentUpdate(BaseModel):
    """Schema for updating a department."""

    name: Optional[str] = Field(
        default=None,
        min_length=1,
        max_length=200,
    )
    parent_id: Optional[int] = None

    @field_validator("name")
    @classmethod
    def trim_name(cls, value: Optional[str]) -> Optional[str]:
        """Trim department name if provided."""

        if value is None:
            return value

        value = value.strip()

        if not value:
            raise ValueError("Department name must not be empty.")

        return value


class DepartmentResponse(BaseModel):
    """Schema for department response."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    parent_id: Optional[int]
    created_at: datetime


class DepartmentTreeResponse(DepartmentResponse):
    """Schema for department tree response."""

    children: list["DepartmentTreeResponse"] = Field(default_factory=list)
    employees: list[EmployeeResponse] = Field(default_factory=list)


DepartmentTreeResponse.model_rebuild()


class DepartmentDetailResponse(BaseModel):
    """Schema for department details with employees and subtree."""

    department: DepartmentResponse
    employees: list[EmployeeResponse] = Field(default_factory=list)
    children: list[DepartmentTreeResponse] = Field(default_factory=list)
