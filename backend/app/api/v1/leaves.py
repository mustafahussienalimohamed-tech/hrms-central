from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from uuid import UUID
from pydantic import BaseModel
from datetime import date
from decimal import Decimal

from app.core.database import get_db
from app.models.leave import LeaveRequest, LeaveBalance, LeaveType
from app.models.employee import Employee

router = APIRouter()

class LeaveRequestCreate(BaseModel):
    employee_id: UUID
    leave_type: str
    from_date: date
    to_date: date
    days_count: Decimal
    reason: Optional[str] = None

class LeaveRequestOut(BaseModel):
    id: UUID
    employee_id: UUID
    leave_type: str
    from_date: date
    to_date: date
    days_count: Decimal
    reason: Optional[str]
    status: str
    created_at: Optional[date] = None

    class Config:
        from_attributes = True

class LeaveBalanceOut(BaseModel):
    employee_id: UUID
    year: int
    annual_balance: Decimal
    casual_balance: Decimal
    used_annual: Decimal
    used_casual: Decimal
    remaining_annual: Decimal = Decimal("0")
    remaining_casual: Decimal = Decimal("0")

    class Config:
        from_attributes = True

@router.get("/requests", response_model=List[LeaveRequestOut])
def list_leave_requests(
    status: Optional[str] = None,
    employee_id: Optional[UUID] = None,
    db: Session = Depends(get_db),
):
    q = db.query(LeaveRequest)
    if status:
        q = q.filter(LeaveRequest.status == status)
    if employee_id:
        q = q.filter(LeaveRequest.employee_id == employee_id)
    return q.order_by(LeaveRequest.created_at.desc()).limit(100).all()

@router.post("/requests", response_model=LeaveRequestOut, status_code=201)
def create_leave_request(data: LeaveRequestCreate, db: Session = Depends(get_db)):
    emp = db.query(Employee).filter(Employee.id == data.employee_id).first()
    if not emp:
        raise HTTPException(404, "الموظف غير موجود")

    req = LeaveRequest(
        employee_id=data.employee_id,
        leave_type=data.leave_type,
        from_date=data.from_date,
        to_date=data.to_date,
        days_count=data.days_count,
        reason=data.reason,
        status="pending",
    )
    db.add(req)
    db.commit()
    db.refresh(req)
    return req

@router.post("/requests/{request_id}/approve", response_model=LeaveRequestOut)
def approve_leave(request_id: UUID, db: Session = Depends(get_db)):
    req = db.query(LeaveRequest).filter(LeaveRequest.id == request_id).first()
    if not req:
        raise HTTPException(404, "الطلب غير موجود")
    if req.status != "pending":
        raise HTTPException(400, "الطلب ليس في حالة انتظار")

    req.status = "approved"
    # خصم من الرصيد
    year = req.from_date.year
    balance = db.query(LeaveBalance).filter(
        LeaveBalance.employee_id == req.employee_id,
        LeaveBalance.year == year
    ).first()
    if not balance:
        balance = LeaveBalance(employee_id=req.employee_id, year=year)
        db.add(balance)
        db.flush()

    if req.leave_type == LeaveType.annual or req.leave_type == "annual":
        balance.used_annual = (balance.used_annual or 0) + req.days_count
    elif req.leave_type == LeaveType.casual or req.leave_type == "casual":
        balance.used_casual = (balance.used_casual or 0) + req.days_count
    elif req.leave_type == LeaveType.sick or req.leave_type == "sick":
        balance.used_sick = (balance.used_sick or 0) + req.days_count

    db.commit()
    db.refresh(req)
    return req

@router.post("/requests/{request_id}/reject", response_model=LeaveRequestOut)
def reject_leave(request_id: UUID, db: Session = Depends(get_db)):
    req = db.query(LeaveRequest).filter(LeaveRequest.id == request_id).first()
    if not req:
        raise HTTPException(404, "الطلب غير موجود")
    req.status = "rejected"
    db.commit()
    db.refresh(req)
    return req

@router.get("/balances/{employee_id}", response_model=LeaveBalanceOut)
def get_leave_balance(employee_id: UUID, year: int = 2026, db: Session = Depends(get_db)):
    balance = db.query(LeaveBalance).filter(
        LeaveBalance.employee_id == employee_id,
        LeaveBalance.year == year
    ).first()
    if not balance:
        # إنشاء رصيد افتراضي حسب المواصفات (21 سنوي + 6 عارضة)
        balance = LeaveBalance(
            employee_id=employee_id,
            year=year,
            annual_balance=21,
            casual_balance=6,
        )
        db.add(balance)
        db.commit()
        db.refresh(balance)

    return LeaveBalanceOut(
        employee_id=balance.employee_id,
        year=balance.year,
        annual_balance=balance.annual_balance,
        casual_balance=balance.casual_balance,
        used_annual=balance.used_annual or 0,
        used_casual=balance.used_casual or 0,
        remaining_annual=(balance.annual_balance or 21) - (balance.used_annual or 0),
        remaining_casual=(balance.casual_balance or 6) - (balance.used_casual or 0),
    )
