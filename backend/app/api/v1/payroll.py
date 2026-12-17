from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from uuid import UUID
from pydantic import BaseModel
from datetime import date
from decimal import Decimal

from app.core.database import get_db
from app.models.payroll import PayrollRun, PayrollItem, PayrollPeriodType
from app.models.employee import Employee
from app.models.user import User

router = APIRouter()

# ترتيب الاعتماد حسب المواصفات
APPROVAL_FLOW = [
    ("draft", "prepared", "prepared_by", "prepared_at", "payroll_head"),
    ("prepared", "hr_approved", "hr_approved_by", "hr_approved_at", "hr_manager"),
    ("hr_approved", "auditor_reviewed", "auditor_reviewed_by", "auditor_reviewed_at", "internal_auditor"),
    ("auditor_reviewed", "finance_approved", "finance_approved_by", "finance_approved_at", "finance_manager"),
    ("finance_approved", "ceo_approved", "ceo_approved_by", "ceo_approved_at", "ceo"),
    ("ceo_approved", "finalized", None, None, None),
]

STATUS_LABELS = {
    "draft": "مسودة",
    "prepared": "تم الإعداد (رئيس المرتبات)",
    "hr_approved": "اعتماد الموارد البشرية",
    "auditor_reviewed": "مراجعة داخلية",
    "finance_approved": "اعتماد مالي",
    "ceo_approved": "اعتماد تنفيذي",
    "finalized": "نهائي",
}

class PayrollRunCreate(BaseModel):
    period_type: str  # weekly / monthly / production
    period_start: date
    period_end: date
    payment_date: Optional[date] = None
    site_id: Optional[UUID] = None
    notes: Optional[str] = None

class PayrollRunOut(BaseModel):
    id: UUID
    period_type: str
    period_start: date
    period_end: date
    payment_date: Optional[date]
    status: str
    status_label: str = ""
    total_gross: Decimal
    total_deductions: Decimal
    total_net: Decimal
    employees_count: int
    notes: Optional[str]

    class Config:
        from_attributes = True

class PayrollItemOut(BaseModel):
    id: UUID
    employee_id: UUID
    basic_salary: Decimal
    allowances: Decimal
    overtime: Decimal
    bonus: Decimal
    gross_salary: Decimal
    tax: Decimal
    insurance_employee: Decimal
    advance_deduction: Decimal
    penalty: Decimal
    total_deductions: Decimal
    net_salary: Decimal

    class Config:
        from_attributes = True

@router.get("/runs", response_model=List[PayrollRunOut])
def list_payroll_runs(status: Optional[str] = None, db: Session = Depends(get_db)):
    q = db.query(PayrollRun)
    if status:
        q = q.filter(PayrollRun.status == status)
    runs = q.order_by(PayrollRun.created_at.desc()).limit(50).all()
    result = []
    for r in runs:
        out = PayrollRunOut(
            id=r.id,
            period_type=r.period_type.value if hasattr(r.period_type, "value") else str(r.period_type),
            period_start=r.period_start,
            period_end=r.period_end,
            payment_date=r.payment_date,
            status=r.status,
            status_label=STATUS_LABELS.get(r.status, r.status),
            total_gross=r.total_gross or 0,
            total_deductions=r.total_deductions or 0,
            total_net=r.total_net or 0,
            employees_count=r.employees_count or 0,
            notes=r.notes,
        )
        result.append(out)
    return result

@router.post("/runs", response_model=PayrollRunOut, status_code=201)
def create_payroll_run(data: PayrollRunCreate, db: Session = Depends(get_db)):
    run = PayrollRun(
        period_type=data.period_type,
        period_start=data.period_start,
        period_end=data.period_end,
        payment_date=data.payment_date,
        site_id=data.site_id,
        notes=data.notes,
        status="draft",
    )
    db.add(run)
    db.commit()
    db.refresh(run)
    return PayrollRunOut(
        id=run.id,
        period_type=str(run.period_type.value if hasattr(run.period_type, "value") else run.period_type),
        period_start=run.period_start,
        period_end=run.period_end,
        payment_date=run.payment_date,
        status=run.status,
        status_label=STATUS_LABELS.get(run.status, run.status),
        total_gross=0,
        total_deductions=0,
        total_net=0,
        employees_count=0,
        notes=run.notes,
    )

@router.post("/runs/{run_id}/generate")
def generate_payroll_items(run_id: UUID, db: Session = Depends(get_db)):
    """إنشاء بنود المسير من الموظفين النشطين (نسخة مبسطة)"""
    run = db.query(PayrollRun).filter(PayrollRun.id == run_id).first()
    if not run:
        raise HTTPException(404, "المسير غير موجود")
    if run.status not in ("draft", "prepared"):
        raise HTTPException(400, "لا يمكن إعادة توليد مسير معتمد")

    # حذف البنود القديمة إن وجدت
    db.query(PayrollItem).filter(PayrollItem.payroll_run_id == run_id).delete()

    employees = db.query(Employee).filter(Employee.status == "active")
    if run.site_id:
        employees = employees.filter(Employee.site_id == run.site_id)
    employees = employees.all()

    total_gross = Decimal("0")
    total_ded = Decimal("0")
    total_net = Decimal("0")

    for emp in employees:
        basic = emp.basic_salary or Decimal("0")
        allowances = (
            (emp.transport_allowance or 0) +
            (emp.meal_allowance or 0) +
            (emp.housing_allowance or 0)
        )
        gross = basic + Decimal(str(allowances))
        # نسب مبسطة مؤقتة (يتم استبدالها بمحرك الضرائب لاحقاً)
        insurance_emp = (gross * Decimal("0.11")).quantize(Decimal("0.01"))  # تقريبي
        tax = Decimal("0")  # يتم حسابه لاحقاً حسب الشرائح
        deductions = insurance_emp + tax
        net = gross - deductions

        item = PayrollItem(
            payroll_run_id=run.id,
            employee_id=emp.id,
            basic_salary=basic,
            allowances=allowances,
            gross_salary=gross,
            insurance_employee=insurance_emp,
            tax=tax,
            total_deductions=deductions,
            net_salary=net,
        )
        db.add(item)
        total_gross += gross
        total_ded += deductions
        total_net += net

    run.total_gross = total_gross
    run.total_deductions = total_ded
    run.total_net = total_net
    run.employees_count = len(employees)
    run.status = "prepared"

    db.commit()
    return {
        "message": f"تم توليد المسير لـ {len(employees)} موظف",
        "total_gross": float(total_gross),
        "total_net": float(total_net),
        "employees_count": len(employees),
        "status": run.status,
    }

@router.post("/runs/{run_id}/approve")
def approve_payroll_run(run_id: UUID, db: Session = Depends(get_db)):
    """الانتقال للمرحلة التالية في الاعتماد الخماسي"""
    run = db.query(PayrollRun).filter(PayrollRun.id == run_id).first()
    if not run:
        raise HTTPException(404, "المسير غير موجود")

    current = run.status
    next_status = None
    for from_s, to_s, *_ in APPROVAL_FLOW:
        if from_s == current:
            next_status = to_s
            break

    if not next_status:
        raise HTTPException(400, f"لا يمكن اعتماد المسير في حالة: {current}")

    run.status = next_status
    db.commit()
    return {
        "id": str(run.id),
        "old_status": current,
        "new_status": next_status,
        "status_label": STATUS_LABELS.get(next_status, next_status),
        "message": f"تم الاعتماد: {STATUS_LABELS.get(next_status, next_status)}",
    }

@router.get("/runs/{run_id}/items", response_model=List[PayrollItemOut])
def get_payroll_items(run_id: UUID, db: Session = Depends(get_db)):
    items = db.query(PayrollItem).filter(PayrollItem.payroll_run_id == run_id).all()
    return items

@router.get("/runs/{run_id}")
def get_payroll_run(run_id: UUID, db: Session = Depends(get_db)):
    run = db.query(PayrollRun).filter(PayrollRun.id == run_id).first()
    if not run:
        raise HTTPException(404, "المسير غير موجود")
    return {
        "id": str(run.id),
        "period_type": str(run.period_type.value if hasattr(run.period_type, "value") else run.period_type),
        "period_start": run.period_start,
        "period_end": run.period_end,
        "status": run.status,
        "status_label": STATUS_LABELS.get(run.status, run.status),
        "total_gross": float(run.total_gross or 0),
        "total_deductions": float(run.total_deductions or 0),
        "total_net": float(run.total_net or 0),
        "employees_count": run.employees_count or 0,
        "notes": run.notes,
    }
