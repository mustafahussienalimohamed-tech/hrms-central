# دليل التطوير - HRMS Central

## البدء السريع

```bash
# 1. انسخ ملف البيئة
cp .env.example .env

# 2. شغل باستخدام Docker
docker-compose up -d

# 3. افتح
# - Frontend: http://localhost:5173
# - Backend API Docs: http://localhost:8000/docs
```

## هيكل قاعدة البيانات

الملف الرئيسي: `database/schema.sql`

يحتوي على كل الجداول حسب المواصفات:
- الهيكل التنظيمي (sites → factories → departments → sections)
- الموظفين (ملف شامل)
- الحضور والورديات والاستثناءات
- الإجازات والسلف والعقود
- المسيرات مع الاعتماد الخماسي
- تقييم الأداء
- الضرائب والتأمينات
- سجلات الرقابة (Audit)

## إضافة وحدة جديدة

1. أنشئ Model في `backend/app/models/`
2. أنشئ Schema في `backend/app/schemas/`
3. أنشئ Service في `backend/app/services/`
4. أنشئ Router في `backend/app/api/v1/`
5. سجّل الـ Router في `api.py`
6. أنشئ الصفحة في Frontend تحت `src/pages/`

## الصلاحيات

استخدم dependency في FastAPI للتحقق من الدور:

```python
from app.core.deps import get_current_user, require_roles

@router.post("/")
def create_something(
    current_user = Depends(require_roles(["hr_manager", "payroll_head"]))
):
    ...
```

## ملاحظات مهمة من المواصفات

- أي مبلغ زيادة على الراتب → يحتاج اعتمادين
- رقابة على تعديل البصمة والراتب
- المسير النهائي PDF رسمي بعد اعتماد CEO
