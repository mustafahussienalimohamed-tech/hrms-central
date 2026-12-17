from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
from pydantic import BaseModel
from datetime import time
from decimal import Decimal

from app.core.database import get_db
from app.models.shift import Shift

router = APIRouter()

class ShiftOut(BaseModel):
    id: UUID
    code: str
    name_ar: str
    shift_type: str
    start_time: time
    end_time: time
    work_hours: Decimal
    is_flexible: bool
    is_active: bool
    class Config:
        from_attributes = True

@router.get("/", response_model=List[ShiftOut])
def list_shifts(db: Session = Depends(get_db)):
    return db.query(Shift).filter(Shift.is_active == True).all()
