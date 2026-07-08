from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime


class MedicationBase(BaseModel):
    """Schema cơ bản cho Medication"""
    name: str = Field(..., min_length=1, max_length=255, description="Tên thuốc")
    form: str = Field(..., min_length=1, max_length=100, description="Dạng bào chế (Viên, Nước, Kem, ...)")
    dosage: str = Field(..., min_length=1, max_length=100, description="Liều lượng (500mg, 2 viên, ...)")
    stock: float = Field(..., ge=0, description="Tồn kho (phải >= 0)")


class MedicationCreate(MedicationBase):
    """Schema cho việc tạo Medication (POST request)"""
    pass


class MedicationUpdate(BaseModel):
    """Schema cho việc cập nhật Medication (PUT request)"""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    form: Optional[str] = Field(None, min_length=1, max_length=100)
    dosage: Optional[str] = Field(None, min_length=1, max_length=100)
    stock: Optional[float] = Field(None, ge=0)


class MedicationResponse(MedicationBase):
    """Schema cho response (GET, POST)"""
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
