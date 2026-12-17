from sqlalchemy import (
    Column, String, Boolean, DateTime, ForeignKey, Enum,
    Date, Numeric, Text
)
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
import enum

from app.core.database import Base

class GenderType(str, enum.Enum):
    male = "male"
    female = "female"

class MaritalStatus(str, enum.Enum):
    single = "single"
    married = "married"
    divorced = "divorced"
    widowed = "widowed"

class EmployeeStatus(str, enum.Enum):
    active = "active"
    probation = "probation"
    suspended = "suspended"
    terminated = "terminated"
    resigned = "resigned"
    contract_ended = "contract_ended"

class ContractType(str, enum.Enum):
    permanent = "permanent"
    fixed_term = "fixed_term"
    seasonal = "seasonal"
    production = "production"

class WageType(str, enum.Enum):
    monthly = "monthly"
    daily = "daily"
    piece_rate = "piece_rate"

class PaymentMethod(str, enum.Enum):
    bank = "bank"
    cash = "cash"
    check = "check"

class Employee(Base):
    __tablename__ = "employees"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    emp_code = Column(String(20), unique=True, nullable=False, index=True)
    full_name_ar = Column(String(200), nullable=False)
    full_name_en = Column(String(200))
    national_id = Column(String(14), unique=True, index=True)
    birth_date = Column(Date)
    gender = Column(Enum(GenderType))
    marital_status = Column(Enum(MaritalStatus))
    nationality = Column(String(50), default="مصري")
    religion = Column(String(50))
    photo_path = Column(String(500))

    phone_primary = Column(String(20))
    phone_secondary = Column(String(20))
    address_detailed = Column(Text)
    governorate = Column(String(100))
    city = Column(String(100))

    hire_date = Column(Date, nullable=False)
    work_start_date = Column(Date)
    contract_type = Column(Enum(ContractType))
    status = Column(Enum(EmployeeStatus), default=EmployeeStatus.active)

    site_id = Column(UUID(as_uuid=True), ForeignKey("sites.id"))
    factory_id = Column(UUID(as_uuid=True), ForeignKey("factories.id"))
    department_id = Column(UUID(as_uuid=True), ForeignKey("departments.id"))
    section_id = Column(UUID(as_uuid=True), ForeignKey("sections.id"))

    job_title = Column(String(150))
    job_grade = Column(String(50))
    direct_manager_id = Column(UUID(as_uuid=True), ForeignKey("employees.id"))
    higher_manager_id = Column(UUID(as_uuid=True), ForeignKey("employees.id"))
    cost_center_id = Column(UUID(as_uuid=True), nullable=True)  # FK to cost_centers later

    work_nature = Column(String(100))
    work_system = Column(String(100))
    probation_end_date = Column(Date)
    contract_end_date = Column(Date)

    wage_type = Column(Enum(WageType), default=WageType.monthly)
    basic_salary = Column(Numeric(12, 2), default=0)
    job_salary = Column(Numeric(12, 2), default=0)
    allowances = Column(JSONB, default={})
    transport_allowance = Column(Numeric(10, 2), default=0)
    meal_allowance = Column(Numeric(10, 2), default=0)
    housing_allowance = Column(Numeric(10, 2), default=0)
    total_salary = Column(Numeric(12, 2), default=0)
    payment_method = Column(Enum(PaymentMethod), default=PaymentMethod.bank)
    bank_account = Column(String(50))
    bank_name = Column(String(100))

    insurance_number = Column(String(50))
    insurance_start_date = Column(Date)
    insurance_salary = Column(Numeric(12, 2))
    insurance_office = Column(String(100))
    insurance_status = Column(String(50))

    fingerprint_id = Column(String(50))
    default_shift_id = Column(UUID(as_uuid=True), nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    updated_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))

    # Relationships
    site = relationship("Site", back_populates="employees")
