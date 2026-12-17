from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from uuid import UUID
from pydantic import BaseModel, Field
from datetime import date
from decimal import Decimal

from app.core.database import get_db
from app.core.deps import get_current_user, require_roles
from app.models.employee import Employee
from app.models.user import User
from app.models.organization import Site, Department

router = APIRouter()

class EmployeeOut(BaseModel):
    id: UUID
    emp_code: str
    full_name_ar: str
    full_name_en: Optional[str] = None
    national_id: Optional[str] = None
    job_title: Optional[str] = None
    status: str
    hire_date: date
    basic_salary: Decimal
    total_salary: Optional[Decimal] = None
    site_id: Optional[UUID] = None
    department_id: Optional[UUID] = None
    phone_primary: Optional[str] = None
    gender: Optional[str] = None

    class Config:
        from_attributes = True

class EmployeeDetail(EmployeeOut):
    birth_date: Optional[date] = None
    marital_status: Optional[str] = None
    nationality: Optional[str] = None
    address_detailed: Optional[str] = None
    governorate: Optional[str] = None
    city: Optional[str] = None
    work_start_date: Optional[date] = None
    contract_type: Optional[str] = None
    job_grade: Optional[str] = None
    wage_type: Optional[str] = None
    job_salary: Optional[Decimal] = None
    transport_allowance: Optional[Decimal] = None
    meal_allowance: Optional[Decimal] = None
    housing_allowance: Optional[Decimal] = None
    payment_method: Optional[str] = None
    bank_account: Optional[str] = None
    bank_name: Optional[str] = None
    insurance_number: Optional[str] = None
    insurance_salary: Optional[Decimal] = None
    fingerprint_id: Optional[str] = None
    contract_end_date: Optional[date] = None

class EmployeeCreate(BaseModel):
    emp_code: str = Field(..., min_length=1, max_length=20)
    full_name_ar: str = Field(..., min_length=2)
    full_name_en: Optional[str] = None
    national_id: Optional[str] = None
    hire_date: date
    job_title: Optional[str] = None
    basic_salary: Decimal = Decimal("0")
    total_salary: Optional[Decimal] = None
    site_id: Optional[UUID] = None
    department_id: Optional[UUID] = None
    factory_id: Optional[UUID] = None
    phone_primary: Optional[str] = None
    gender: Optional[str] = None
    wage_type: str = "monthly"
    contract_type: Optional[str] = None

class EmployeeUpdate(BaseModel):
    full_name_ar: Optional[str] = None
    job_title: Optional[str] = None
    basic_salary: Optional[Decimal] = None
    total_salary: Optional[Decimal] = None
    phone_primary: Optional[str] = None
    status: Optional[str] = None
    department_id: Optional[UUID] = None
    site_id: Optional[UUID] = None
    job_grade: Optional[str] = None
    transport_allowance: Optional[Decimal] = None
    meal_allowance: Optional[Decimal] = None
    housing_allowance: Optional[Decimal] = None

@router.get("/", response_model=List[EmployeeOut])
def list_employees(
    skip: int = 0,
    limit: int = 50,
    status: Optional[str] = None,
    site_id: Optional[UUID] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db),
    # current_user: User = Depends(get_current_user),  # فعّل لاحقاً
):
    query = db.query(Employee)
    if status:
        query = query.filter(Employee.status == status)
    if site_id:
        query = query.filter(Employee.site_id == site_id)
    if search:
        like = f"%{search}%"
        query = query.filter(
            (Employee.full_name_ar.ilike(like)) |
            (Employee.emp_code.ilike(like)) |
            (Employee.national_id.ilike(like)) |
            (Employee.job_title.ilike(like))
        )
    return query.order_by(Employee.emp_code).offset(skip).limit(limit).all()

@router.get("/count")
def count_employees(db: Session = Depends(get_db)):
    total = db.query(Employee).count()
    active = db.query(Employee).filter(Employee.status == "active").count()
    return {"total": total, "active": active}

@router.get("/{employee_id}", response_model=EmployeeDetail)
def get_employee(employee_id: UUID, db: Session = Depends(get_db)):
    emp = db.query(Employee).filter(Employee.id == employee_id).first()
    if not emp:
        raise HTTPException(status_code=404, detail="الموظف غير موجود")
    return emp

@router.post("/", response_model=EmployeeOut, status_code=201)
def create_employee(
    emp_in: EmployeeCreate,
    db: Session = Depends(get_db),
    # current_user: User = Depends(require_roles(["hr_manager", "payroll_head", "system_admin"])),
):
    exists = db.query(Employee).filter(Employee.emp_code == emp_in.emp_code).first()
    if exists:
        raise HTTPException(status_code=400, detail="كود الموظف موجود مسبقاً")

    if emp_in.national_id:
        nid_exists = db.query(Employee).filter(Employee.national_id == emp_in.national_id).first()
        if nid_exists:
            raise HTTPException(status_code=400, detail="الرقم القومي مسجل مسبقاً")

    data = emp_in.model_dump()
    if data.get("total_salary") is None:
        data["total_salary"] = data.get("basic_salary", 0)

    emp = Employee(**data)
    db.add(emp)
    db.commit()
    db.refresh(emp)
    return emp

@router.patch("/{employee_id}", response_model=EmployeeOut)
def update_employee(
    employee_id: UUID,
    emp_in: EmployeeUpdate,
    db: Session = Depends(get_db),
):
    emp = db.query(Employee).filter(Employee.id == employee_id).first()
    if not emp:
        raise HTTPException(status_code=404, detail="الموظف غير موجود")

    update_data = emp_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(emp, field, value)

    db.commit()
    db.refresh(emp)
    return emp
