from sqlalchemy import (
    Column, String, Boolean, DateTime, ForeignKey, Enum,
    Date, Numeric, Integer, Text
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
import uuid
import enum

from app.core.database import Base

class LeaveType(str, enum.Enum):
    annual = "annual"
    casual = "casual"
    sick = "sick"
    unpaid = "unpaid"
    maternity = "maternity"
    other = "other"

class LeaveBalance(Base):
    __tablename__ = "leave_balances"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    employee_id = Column(UUID(as_uuid=True), ForeignKey("employees.id"), nullable=False)
    year = Column(Integer, nullable=False)
    annual_balance = Column(Numeric(5, 2), default=21)
    casual_balance = Column(Numeric(5, 2), default=6)
    sick_balance = Column(Numeric(5, 2), default=0)
    used_annual = Column(Numeric(5, 2), default=0)
    used_casual = Column(Numeric(5, 2), default=0)
    used_sick = Column(Numeric(5, 2), default=0)

class LeaveRequest(Base):
    __tablename__ = "leave_requests"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    employee_id = Column(UUID(as_uuid=True), ForeignKey("employees.id"), nullable=False)
    leave_type = Column(Enum(LeaveType), nullable=False)
    from_date = Column(Date, nullable=False)
    to_date = Column(Date, nullable=False)
    days_count = Column(Numeric(5, 2), nullable=False)
    reason = Column(Text)
    status = Column(String(30), default="pending")  # pending / approved / rejected / cancelled
    requested_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    approved_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    approved_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
