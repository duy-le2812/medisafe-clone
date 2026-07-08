from sqlalchemy import Column, Integer, String, Float, DateTime
from sqlalchemy.sql import func
from app.database import Base


class Medication(Base):
    """
    Model cho bảng Medication (Thuốc)
    Lưu trữ thông tin các loại thuốc mà người dùng đang sử dụng
    """
    __tablename__ = "medications"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)  # Tên thuốc (Panadol, ...)
    form = Column(String(100), nullable=False)  # Dạng bào chế (Viên, Nước, Kem, ...)
    dosage = Column(String(100), nullable=False)  # Liều lượng (500mg, 2 viên, ...)
    stock = Column(Float, nullable=False, default=0)  # Tồn kho (số lượng)
    created_at = Column(DateTime, server_default=func.now())  # Thời gian tạo
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())  # Thời gian cập nhật
