from sqlalchemy import (
    Column, String, Boolean, DateTime, ForeignKey, Enum,
    Date, Numeric, Integer, Text, Time
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
import enum

from app.core.database import Base

class MovementType(str, enum.Enum):
    shift_change = "shift_change"
    hours_change = "hours_change"
    permission = "permission"
    mission = "mission"
    leave = "leave"
    penalty = "penalty"
    bonus = "bonus"
    overtime_exception = "overtime_exception"

class AttendanceDaily(Base):
    __tablename__ = "attendance_daily"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    employee_id = Column(UUID(as_uuid=True), ForeignKey("employees.id"), nullable=False)
    work_date = Column(Date, nullable=False)
    shift_id = Column(UUID(as_uuid=True), ForeignKey("shifts.id"))
    first_in = Column(DateTime(timezone=True))
    last_out = Column(DateTime(timezone=True))
    worked_hours = Column(Numeric(5, 2), default=0)
    late_minutes = Column(Integer, default=0)
    early_leave_min = Column(Integer, default=0)
    overtime_hours = Column(Numeric(5, 2), default=0)
    status = Column(String(30), default="present")
    is_locked = Column(Boolean, default=False)
    notes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

class AttendanceException(Base):
    __tablename__ = "attendance_exceptions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    employee_id = Column(UUID(as_uuid=True), ForeignKey("employees.id"), nullable=False)
    movement_type = Column(Enum(MovementType), nullable=False)
    from_date = Column(Date, nullable=False)
    to_date = Column(Date, nullable=False)
    new_shift_id = Column(UUID(as_uuid=True), ForeignKey("shifts.id"), nullable=True)
    new_hours = Column(Numeric(5, 2))
    hour_value = Column(Numeric(8, 2))
    amount = Column(Numeric(12, 2))
    reason = Column(Text)
    requires_approval = Column(Boolean, default=False)
    approval_status = Column(String(30), default="pending")
    approved_by_payroll = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    approved_by_hr = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    approved_at = Column(DateTime(timezone=True))
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
