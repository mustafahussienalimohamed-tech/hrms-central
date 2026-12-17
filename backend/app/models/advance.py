from sqlalchemy import (
    Column, String, DateTime, ForeignKey, Date, Numeric, Integer, Text
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
import uuid

from app.core.database import Base

class Advance(Base):
    __tablename__ = "advances"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    employee_id = Column(UUID(as_uuid=True), ForeignKey("employees.id"), nullable=False)
    amount = Column(Numeric(12, 2), nullable=False)
    request_date = Column(Date, nullable=False)
    reason = Column(Text)
    installments_count = Column(Integer, nullable=False)
    installment_amount = Column(Numeric(12, 2), nullable=False)
    start_deduction_date = Column(Date)
    remaining_amount = Column(Numeric(12, 2), nullable=False)
    status = Column(String(30), default="active")  # active / completed / cancelled
    approved_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class AdvanceInstallment(Base):
    __tablename__ = "advance_installments"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    advance_id = Column(UUID(as_uuid=True), ForeignKey("advances.id", ondelete="CASCADE"), nullable=False)
    due_date = Column(Date, nullable=False)
    amount = Column(Numeric(12, 2), nullable=False)
    paid_amount = Column(Numeric(12, 2), default=0)
    payroll_run_id = Column(UUID(as_uuid=True), nullable=True)
    status = Column(String(30), default="pending")  # pending / deducted / waived
    created_at = Column(DateTime(timezone=True), server_default=func.now())
