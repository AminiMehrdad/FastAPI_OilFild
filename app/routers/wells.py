# routers/wells.py
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import date

from app.database import get_db
from app.models import Well, OperationalData, ProductionData, OilField
from app.schemas import WellResponse, OperationalDataResponse, ProductionDataResponse

router = APIRouter(prefix="/api/v1/wells", tags=["Wells"])

@router.get("/", response_model=List[WellResponse])
def get_wells(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    oil_field_id: Optional[int] = None,
    well_type: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """دریافت لیست چاه‌ها با فیلتر"""
    query = db.query(Well)
    
    if oil_field_id:
        query = query.filter(Well.oil_field_id == oil_field_id)
    
    if well_type:
        query = query.filter(Well.well_type == well_type)
    
    wells = query.offset(skip).limit(limit).all()
    return wells

@router.get("/{well_id}", response_model=WellResponse)
def get_well(well_id: int, db: Session = Depends(get_db)):
    """دریافت اطلاعات یک چاه"""
    well = db.query(Well).filter(Well.id == well_id).first()
    if not well:
        raise HTTPException(status_code=404, detail="چاه یافت نشد")
    return well

@router.get("/{well_id}/operational-data", response_model=List[OperationalDataResponse])
def get_well_operational_data(
    well_id: int,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(1000, ge=1, le=10000),
    db: Session = Depends(get_db)
):
    """دریافت داده‌های عملیاتی یک چاه"""
    query = db.query(OperationalData).filter(OperationalData.well_id == well_id)
    
    if start_date:
        query = query.filter(OperationalData.record_date >= start_date)
    
    if end_date:
        query = query.filter(OperationalData.record_date <= end_date)
    
    data = query.order_by(OperationalData.record_date).offset(skip).limit(limit).all()
    return data

@router.get("/{well_id}/production-data", response_model=List[ProductionDataResponse])
def get_well_production_data(
    well_id: int,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(1000, ge=1, le=10000),
    db: Session = Depends(get_db)
):
    """دریافت داده‌های تولید یک چاه"""
    query = db.query(ProductionData).filter(ProductionData.well_id == well_id)
    
    if start_date:
        query = query.filter(ProductionData.record_date >= start_date)
    
    if end_date:
        query = query.filter(ProductionData.record_date <= end_date)
    
    data = query.order_by(ProductionData.record_date).offset(skip).limit(limit).all()
    return data
