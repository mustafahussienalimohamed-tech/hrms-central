from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from uuid import UUID
from pydantic import BaseModel
from datetime import date, timedelta
from decimal import Decimal

from app.core.database import get_db
from app.models.advance import Advance, AdvanceInstallment
from app.models.employee import Employee

router = APIRouter()

class AdvanceCreate(BaseModel):
    employee_id: UUID
    amount: Decimal
    request_date: date
    reason: Optional[str] = None
    installments_count: int
    start_deduction_date: Optional[date] = None

class AdvanceOut(BaseModel):
    id: UUID
    employee_id: UUID
    amount: Decimal
    request_date: date
    reason: Optional[str]
    installments_count: int
    installment_amount: Decimal
    remaining_amount: Decimal
    status: str

    class Config:
        from_attributes = True

@router.get("/", response_model=List[AdvanceOut])
def list_advances(
    status: Optional[str] = None,
    employee_id: Optional[UUID] = None,
    db: Session = Depends(get_db),
):
    q = db.query(Advance)
    if status:
        q = q.filter(Advance.status == status)
    if employee_id:
        q = q.filter(Advance.employee_id == employee_id)
    return q.order_by(Advance.created_at.desc()).limit(100).all()

@router.post("/", response_model=AdvanceOut, status_code=201)
def create_advance(data: AdvanceCreate, db: Session = Depends(get_db)):
    emp = db.query(Employee).filter(Employee.id == data.employee_id).first()
    if not emp:
        raise HTTPException(404, "الموظف غير موجود")

    if data.installments_count < 1:
        raise HTTPException(400, "عدد الأقساط يجب أن يكون 1 على الأقل")

    installment_amount = (data.amount / data.installments_count).quantize(Decimal("0.01"))
    start_date = data.start_deduction_date or data.request_date

    adv = Advance(
        employee_id=data.employee_id,
        amount=data.amount,
        request_date=data.request_date,
        reason=data.reason,
        installments_count=data.installments_count,
        installment_amount=installment_amount,
        start_deduction_date=start_date,
        remaining_amount=data.amount,
        status="active",
    )
    db.add(adv)
    db.flush()

    # إنشاء جدول الأقساط
    for i in range(data.installments_count):
        due = start_date + timedelta(days=30 * i)
        inst = AdvanceInstallment(
            advance_id=adv.id,
            due_date=due,
            amount=installment_amount,
            status="pending",
        )
        db.add(inst)

    db.commit()
    db.refresh(adv)
    return adv

@router.get("/{advance_id}/installments")
def get_installments(advance_id: UUID, db: Session = Depends(get_db)):
    insts = db.query(AdvanceInstallment).filter(
        AdvanceInstallment.advance_id == advance_id
    ).order_by(AdvanceInstallment.due_date).all()
    return [
        {
            "id": str(i.id),
            "due_date": i.due_date,
            "amount": float(i.amount),
            "paid_amount": float(i.paid_amount or 0),
            "status": i.status,
        }
        for i in insts
    ]
