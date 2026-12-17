from sqlalchemy import (
    Column, String, DateTime, ForeignKey, Enum, Date, Numeric, Integer, Text
)
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import func
import uuid
import enum

from app.core.database import Base

class PayrollPeriodType(str, enum.Enum):
    weekly = "weekly"
    monthly = "monthly"
    production = "production"

class PayrollRun(Base):
    __tablename__ = "payroll_runs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    period_type = Column(Enum(PayrollPeriodType), nullable=False)
    period_start = Column(Date, nullable=False)
    period_end = Column(Date, nullable=False)
    payment_date = Column(Date)
    site_id = Column(UUID(as_uuid=True), ForeignKey("sites.id"), nullable=True)
    status = Column(String(30), default="draft")
    # draft → prepared → hr_approved → auditor_reviewed → finance_approved → ceo_approved → finalized
    total_gross = Column(Numeric(15, 2), default=0)
    total_deductions = Column(Numeric(15, 2), default=0)
    total_net = Column(Numeric(15, 2), default=0)
    employees_count = Column(Integer, default=0)

    prepared_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    prepared_at = Column(DateTime(timezone=True))
    hr_approved_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    hr_approved_at = Column(DateTime(timezone=True))
    auditor_reviewed_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    auditor_reviewed_at = Column(DateTime(timezone=True))
    finance_approved_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    finance_approved_at = Column(DateTime(timezone=True))
    ceo_approved_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    ceo_approved_at = Column(DateTime(timezone=True))

    official_pdf_path = Column(String(500))
    notes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

class PayrollItem(Base):
    __tablename__ = "payroll_items"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    payroll_run_id = Column(UUID(as_uuid=True), ForeignKey("payroll_runs.id", ondelete="CASCADE"), nullable=False)
    employee_id = Column(UUID(as_uuid=True), ForeignKey("employees.id"), nullable=False)

    basic_salary = Column(Numeric(12, 2), default=0)
    job_salary = Column(Numeric(12, 2), default=0)
    allowances = Column(Numeric(12, 2), default=0)
    overtime = Column(Numeric(12, 2), default=0)
    bonus = Column(Numeric(12, 2), default=0)
    production_pay = Column(Numeric(12, 2), default=0)
    other_earnings = Column(Numeric(12, 2), default=0)
    gross_salary = Column(Numeric(12, 2), default=0)

    tax = Column(Numeric(12, 2), default=0)
    insurance_employee = Column(Numeric(12, 2), default=0)
    insurance_company = Column(Numeric(12, 2), default=0)
    advance_deduction = Column(Numeric(12, 2), default=0)
    penalty = Column(Numeric(12, 2), default=0)
    absence_deduction = Column(Numeric(12, 2), default=0)
    late_deduction = Column(Numeric(12, 2), default=0)
    other_deductions = Column(Numeric(12, 2), default=0)
    total_deductions = Column(Numeric(12, 2), default=0)

    net_salary = Column(Numeric(12, 2), default=0)
    details = Column(JSONB, default={})
    created_at = Column(DateTime(timezone=True), server_default=func.now())
