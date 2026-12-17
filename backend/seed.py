"""
سكربت تهيئة البيانات الأولية
تشغيل: python seed.py
"""
import sys
sys.path.insert(0, ".")

from sqlalchemy.orm import Session
from app.core.database import SessionLocal, engine, Base
from app.core.security import get_password_hash
from app.models import (
    Site, Factory, Department, Section,
    User, UserRole, Shift, ShiftType, Employee
)
from datetime import date, time
from decimal import Decimal

def seed():
    print("⏳ جاري إنشاء الجداول...")
    Base.metadata.create_all(bind=engine)

    db: Session = SessionLocal()

    try:
        # تحقق إذا كانت البيانات موجودة
        if db.query(Site).count() > 0:
            print("⚠️  البيانات موجودة مسبقاً. تخطي التهيئة.")
            return

        print("📦 إنشاء المواقع...")
        sites_data = [
            ("S01", "الموقع الرئيسي", "Main Site"),
            ("S02", "مصنع 1", "Factory 1"),
            ("S03", "مصنع 2", "Factory 2"),
            ("S04", "فرع القاهرة", "Cairo Branch"),
            ("S05", "فرع الإسكندرية", "Alexandria Branch"),
            ("S06", "فرع الجيزة", "Giza Branch"),
            ("S07", "فرع المنصورة", "Mansoura Branch"),
            ("S08", "فرع أسيوط", "Assiut Branch"),
            ("S09", "فرع السويس", "Suez Branch"),
        ]
        sites = []
        for code, name_ar, name_en in sites_data:
            s = Site(code=code, name_ar=name_ar, name_en=name_en)
            db.add(s)
            sites.append(s)
        db.flush()

        print("🏭 إنشاء المصانع والأقسام...")
        # مصنع رئيسي تحت الموقع الأول
        factory = Factory(site_id=sites[0].id, code="F01", name_ar="المصنع الرئيسي", name_en="Main Factory")
        db.add(factory)
        db.flush()

        dept_hr = Department(factory_id=factory.id, code="HR", name_ar="الموارد البشرية")
        dept_prod = Department(factory_id=factory.id, code="PROD", name_ar="الإنتاج")
        dept_fin = Department(factory_id=factory.id, code="FIN", name_ar="المالية")
        db.add_all([dept_hr, dept_prod, dept_fin])
        db.flush()

        sec1 = Section(department_id=dept_prod.id, code="LINE1", name_ar="خط إنتاج 1")
        sec2 = Section(department_id=dept_prod.id, code="LINE2", name_ar="خط إنتاج 2")
        db.add_all([sec1, sec2])
        db.flush()

        print("👥 إنشاء المستخدمين...")
        users = [
            ("admin", "مدير النظام", UserRole.system_admin, "admin123"),
            ("payroll", "رئيس قسم المرتبات", UserRole.payroll_head, "payroll123"),
            ("hrmanager", "مدير الموارد البشرية", UserRole.hr_manager, "hr123"),
            ("auditor", "المراجع الداخلي", UserRole.internal_auditor, "audit123"),
            ("finance", "المدير المالي", UserRole.finance_manager, "finance123"),
            ("ceo", "المدير التنفيذي", UserRole.ceo, "ceo123"),
            ("sitemgr", "مدير الموقع الرئيسي", UserRole.site_manager, "site123"),
            ("attendance", "مسؤول الحضور", UserRole.attendance_officer, "att123"),
        ]
        for username, full_name, role, password in users:
            u = User(
                username=username,
                full_name=full_name,
                role=role,
                password_hash=get_password_hash(password),
                email=f"{username}@company.com",
                site_id=sites[0].id if role in [UserRole.site_manager, UserRole.attendance_officer] else None,
            )
            db.add(u)
        db.flush()

        print("🕐 إنشاء الورديات...")
        shifts = [
            ("MORNING", "وردية صباحية", ShiftType.morning, time(8, 0), time(16, 0), 8),
            ("EVENING", "وردية مسائية", ShiftType.evening, time(16, 0), time(0, 0), 8),
            ("NIGHT", "وردية ليلية", ShiftType.night, time(0, 0), time(8, 0), 8),
            ("VARIABLE", "وردية متغيرة", ShiftType.variable, time(8, 0), time(16, 0), 8),
        ]
        for code, name, stype, start, end, hours in shifts:
            db.add(Shift(
                code=code, name_ar=name, shift_type=stype,
                start_time=start, end_time=end, work_hours=hours,
                is_flexible=(stype == ShiftType.variable)
            ))
        db.flush()

        print("👤 إنشاء موظفين تجريبيين...")
        employees = [
            ("EMP001", "أحمد محمد علي", "محاسب", Decimal("8000"), dept_fin.id),
            ("EMP002", "فاطمة حسن إبراهيم", "أخصائي موارد بشرية", Decimal("7500"), dept_hr.id),
            ("EMP003", "محمود سعيد عبدالله", "عامل إنتاج", Decimal("4500"), dept_prod.id),
            ("EMP004", "سارة أحمد محمود", "مشرف خط إنتاج", Decimal("6000"), dept_prod.id),
            ("EMP005", "خالد عمر يوسف", "فني صيانة", Decimal("5500"), dept_prod.id),
        ]
        for code, name, title, salary, dept_id in employees:
            emp = Employee(
                emp_code=code,
                full_name_ar=name,
                hire_date=date(2024, 1, 15),
                job_title=title,
                basic_salary=salary,
                total_salary=salary,
                site_id=sites[0].id,
                factory_id=factory.id,
                department_id=dept_id,
                status="active",
                wage_type="monthly",
            )
            db.add(emp)

        db.commit()
        print("✅ تمت تهيئة البيانات بنجاح!")
        print("\n📋 حسابات الدخول:")
        print("   admin / admin123          → مدير النظام")
        print("   hrmanager / hr123         → مدير الموارد البشرية")
        print("   payroll / payroll123      → رئيس قسم المرتبات")
        print("   ceo / ceo123              → المدير التنفيذي")
        print("   ... وباقي الحسابات")

    except Exception as e:
        db.rollback()
        print(f"❌ خطأ: {e}")
        raise
    finally:
        db.close()

if __name__ == "__main__":
    seed()
