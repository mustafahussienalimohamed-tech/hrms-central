from sqlalchemy import Column, String, Boolean, DateTime, Time, Numeric, Enum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
import uuid
import enum

from app.core.database import Base

class ShiftType(str, enum.Enum):
    morning = "morning"
    evening = "evening"
    night = "night"
    variable = "variable"

class Shift(Base):
    __tablename__ = "shifts"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    code = Column(String(20), unique=True, nullable=False)
    name_ar = Column(String(100), nullable=False)
    shift_type = Column(Enum(ShiftType), nullable=False)
    start_time = Column(Time, nullable=False)
    end_time = Column(Time, nullable=False)
    work_hours = Column(Numeric(4, 2), nullable=False)
    is_flexible = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
