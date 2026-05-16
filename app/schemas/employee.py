from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator


class EmployeeCreate(BaseModel):
    """Schema for creating an employee."""

    full_name: str = Field(
        min_length=1,
        max_length=200,
    )

    position: str = Field(
        min_length=1,
        max_length=200,
    )

    hired_at: Optional[date] = None

    @field_validator("full_name", "position")
    @classmethod
    def trim_text_fields(cls, value: str) -> str:
        """Trim text fields and validate that they are not empty."""

        value = value.strip()

        if not value:
            raise ValueError("Field must not be empty.")

        return value


class EmployeeResponse(BaseModel):
    """Schema for emplotee response."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    department_id: int
    full_name: str
    position: str
    hired_at: Optional[date]
    created_at: datetime
