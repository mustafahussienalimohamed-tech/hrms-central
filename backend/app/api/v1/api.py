from fastapi import APIRouter
from app.api.v1 import auth, employees, organization, shifts, leaves, advances, payroll

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["المصادقة - Auth"])
api_router.include_router(employees.router, prefix="/employees", tags=["الموظفين - Employees"])
api_router.include_router(organization.router, prefix="/org", tags=["الهيكل التنظيمي - Organization"])
api_router.include_router(shifts.router, prefix="/shifts", tags=["الورديات - Shifts"])
api_router.include_router(leaves.router, prefix="/leaves", tags=["الإجازات - Leaves"])
api_router.include_router(advances.router, prefix="/advances", tags=["السلف - Advances"])
api_router.include_router(payroll.router, prefix="/payroll", tags=["الرواتب والمسيرات - Payroll"])
