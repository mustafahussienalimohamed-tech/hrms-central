from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from uuid import UUID
from pydantic import BaseModel

from app.core.database import get_db
from app.models.organization import Site, Factory, Department, Section

router = APIRouter()

class SiteOut(BaseModel):
    id: UUID
    code: str
    name_ar: str
    name_en: Optional[str]
    is_active: bool
    class Config:
        from_attributes = True

class FactoryOut(BaseModel):
    id: UUID
    site_id: UUID
    code: str
    name_ar: str
    class Config:
        from_attributes = True

class DepartmentOut(BaseModel):
    id: UUID
    factory_id: UUID
    code: str
    name_ar: str
    class Config:
        from_attributes = True

class SectionOut(BaseModel):
    id: UUID
    department_id: UUID
    code: str
    name_ar: str
    class Config:
        from_attributes = True

@router.get("/sites", response_model=List[SiteOut])
def list_sites(db: Session = Depends(get_db)):
    return db.query(Site).filter(Site.is_active == True).all()

@router.get("/factories", response_model=List[FactoryOut])
def list_factories(site_id: Optional[UUID] = None, db: Session = Depends(get_db)):
    q = db.query(Factory).filter(Factory.is_active == True)
    if site_id:
        q = q.filter(Factory.site_id == site_id)
    return q.all()

@router.get("/departments", response_model=List[DepartmentOut])
def list_departments(factory_id: Optional[UUID] = None, db: Session = Depends(get_db)):
    q = db.query(Department).filter(Department.is_active == True)
    if factory_id:
        q = q.filter(Department.factory_id == factory_id)
    return q.all()

@router.get("/sections", response_model=List[SectionOut])
def list_sections(department_id: Optional[UUID] = None, db: Session = Depends(get_db)):
    q = db.query(Section).filter(Section.is_active == True)
    if department_id:
        q = q.filter(Section.department_id == department_id)
    return q.all()
