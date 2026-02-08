# routers/upload.py
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List
import pandas as pd
from datetime import datetime

from app.database import get_db
from app.models import OilField, Well, OperationalData, ProductionData, WellType
from app.schemas import BulkImportResponse
from app.services.file_processor import FileProcessor

router = APIRouter(prefix="/api/v1/upload", tags=["File Upload"])

@router.post("/wells", response_model=BulkImportResponse)
async def upload_wells_data(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    آپلود فایل Excel/CSV برای ایجاد چاه‌ها
    
    ستون‌های مورد نیاز:
    - well_name (الزامی)
    - oil_field_name (الزامی)
    - well_type (الزامی): production یا injection
    - location_in_field (اختیاری)
    - latitude (اختیاری)
    - longitude (اختیاری)
    """
    
    try:
        # خواندن فایل
        df = await FileProcessor.read_file(file)
        df = FileProcessor.normalize_column_names(df)
        
        # اعتبارسنجی ستون‌های الزامی
        required_columns = ['well_name', 'oil_field_name', 'well_type']
        is_valid, missing = FileProcessor.validate_columns(df, required_columns)
        
        if not is_valid:
            raise HTTPException(
                status_code=400,
                detail=f"ستون‌های الزامی یافت نشد: {', '.join(missing)}"
            )
        
        total_rows = len(df)
        imported_rows = 0
        failed_rows = 0
        errors = []
        
        for index, row in df.iterrows():
            try:
                # ایجاد یا دریافت Oil Field
                oil_field_name = str(row['oil_field_name']).strip()
                oil_field = db.query(OilField).filter(
                    OilField.name == oil_field_name
                ).first()
                
                if not oil_field:
                    oil_field = OilField(name=oil_field_name)
                    db.add(oil_field)
                    db.flush()
                
                # بررسی نوع چاه
                well_type_str = str(row['well_type']).lower().strip()
                if well_type_str not in ['production', 'injection']:
                    raise ValueError(f"نوع چاه نامعتبر: {well_type_str}")
                
                # ایجاد Well
                well_data = {
                    'name': str(row['well_name']).strip(),
                    'oil_field_id': oil_field.id,
                    'well_type': WellType(well_type_str),
                    'location_in_field': str(row.get('location_in_field', '')) if pd.notna(row.get('location_in_field')) else None,
                    'latitude': FileProcessor.clean_numeric_data(row.get('latitude')),
                    'longitude': FileProcessor.clean_numeric_data(row.get('longitude')),
                    'elevation': FileProcessor.clean_numeric_data(row.get('elevation')),
                    'current_status': str(row.get('current_status', '')) if pd.notna(row.get('current_status')) else None,
                }
                
                # بررسی تکراری بودن نام چاه
                existing_well = db.query(Well).filter(Well.name == well_data['name']).first()
                if existing_well:
                    errors.append({
                        'row': index + 2,
                        'error': f"چاه با نام {well_data['name']} قبلاً ثبت شده است"
                    })
                    failed_rows += 1
                    continue
                
                well = Well(**well_data)
                db.add(well)
                imported_rows += 1
                
            except Exception as e:
                failed_rows += 1
                errors.append({
                    'row': index + 2,
                    'error': str(e)
                })
        
        db.commit()
        
        return BulkImportResponse(
            success=True,
            total_rows=total_rows,
            imported_rows=imported_rows,
            failed_rows=failed_rows,
            errors=errors,
            message=f"{imported_rows} چاه با موفقیت ثبت شد"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"خطا در پردازش فایل: {str(e)}")


@router.post("/operational-data", response_model=BulkImportResponse)
async def upload_operational_data(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    آپلود داده‌های عملیاتی
    
    ستون‌های مورد نیاز:
    - well_name (الزامی)
    - record_date (الزامی)
    - onstream_hours
    - well_status
    - downhole_pressure
    - downhole_temperature
    - wellhead_temperature
    - wellhead_pressure
    - choke_size
    - choke_size_percent
    - choke_pressure
    - dp_choke
    """
    
    try:
        df = await FileProcessor.read_file(file)
        df = FileProcessor.normalize_column_names(df)
        
        required_columns = ['well_name', 'record_date']
        is_valid, missing = FileProcessor.validate_columns(df, required_columns)
        
        if not is_valid:
            raise HTTPException(
                status_code=400,
                detail=f"ستون‌های الزامی یافت نشد: {', '.join(missing)}"
            )
        
        # مرتب‌سازی بر اساس تاریخ
        df = FileProcessor.sort_by_date(df, 'record_date')
        
        total_rows = len(df)
        imported_rows = 0
        failed_rows = 0
        errors = []
        
        for index, row in df.iterrows():
            try:
                well_name = str(row['well_name']).strip()
                well = db.query(Well).filter(Well.name == well_name).first()
                
                if not well:
                    raise ValueError(f"چاه با نام {well_name} یافت نشد")
                
                record_date = FileProcessor.parse_date(row['record_date'])
                if not record_date:
                    raise ValueError("تاریخ نامعتبر است")
                
                operational_data = OperationalData(
                    well_id=well.id,
                    record_date=record_date.date(),
                    onstream_hours=FileProcessor.clean_numeric_data(row.get('onstream_hours')),
                    well_status=str(row.get('well_status', '')) if pd.notna(row.get('well_status')) else None,
                    downhole_pressure=FileProcessor.clean_numeric_data(row.get('downhole_pressure')),
                    downhole_temperature=FileProcessor.clean_numeric_data(row.get('downhole_temperature')),
                    wellhead_temperature=FileProcessor.clean_numeric_data(row.get('wellhead_temperature')),
                    wellhead_pressure=FileProcessor.clean_numeric_data(row.get('wellhead_pressure')),
                    choke_size=FileProcessor.clean_numeric_data(row.get('choke_size')),
                    choke_size_percent=FileProcessor.clean_numeric_data(row.get('choke_size_percent')),
                    choke_pressure=FileProcessor.clean_numeric_data(row.get('choke_pressure')),
                    dp_choke=FileProcessor.clean_numeric_data(row.get('dp_choke')),
                    remarks=str(row.get('remarks', '')) if pd.notna(row.get('remarks')) else None,
                )
                
                db.add(operational_data)
                imported_rows += 1
                
            except Exception as e:
                failed_rows += 1
                errors.append({
                    'row': index + 2,
                    'error': str(e)
                })
        
        db.commit()
        
        return BulkImportResponse(
            success=True,
            total_rows=total_rows,
            imported_rows=imported_rows,
            failed_rows=failed_rows,
            errors=errors,
            message=f"{imported_rows} رکورد داده عملیاتی ثبت شد"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"خطا در پردازش فایل: {str(e)}")


@router.post("/production-data", response_model=BulkImportResponse)
async def upload_production_data(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    آپلود داده‌های تولید
    
    ستون‌های مورد نیاز:
    - well_name (الزامی)
    - record_date (الزامی)
    - oil_production
    - gas_production
    - water_production
    - water_injection
    - gas_injection
    """
    
    try:
        df = await FileProcessor.read_file(file)
        df = FileProcessor.normalize_column_names(df)
        
        required_columns = ['well_name', 'record_date']
        is_valid, missing = FileProcessor.validate_columns(df, required_columns)
        
        if not is_valid:
            raise HTTPException(
                status_code=400,
                detail=f"ستون‌های الزامی یافت نشد: {', '.join(missing)}"
            )
        
        df = FileProcessor.sort_by_date(df, 'record_date')
        
        total_rows = len(df)
        imported_rows = 0
        failed_rows = 0
        errors = []
        
        for index, row in df.iterrows():
            try:
                well_name = str(row['well_name']).strip()
                well = db.query(Well).filter(Well.name == well_name).first()
                
                if not well:
                    raise ValueError(f"چاه با نام {well_name} یافت نشد")
                
                record_date = FileProcessor.parse_date(row['record_date'])
                if not record_date:
                    raise ValueError("تاریخ نامعتبر است")
                
                oil_prod = FileProcessor.clean_numeric_data(row.get('oil_production'))
                gas_prod = FileProcessor.clean_numeric_data(row.get('gas_production'))
                water_prod = FileProcessor.clean_numeric_data(row.get('water_production'))
                
                # محاسبه GOR و Water Cut
                gor = None
                water_cut = None
                
                if oil_prod and oil_prod > 0:
                    if gas_prod:
                        gor = gas_prod / oil_prod
                    if water_prod:
                        total_liquid = oil_prod + water_prod
                        water_cut = (water_prod / total_liquid) * 100 if total_liquid > 0 else None
                
                production_data = ProductionData(
                    well_id=well.id,
                    record_date=record_date.date(),
                    oil_production=oil_prod,
                    gas_production=gas_prod,
                    water_production=water_prod,
                    water_injection=FileProcessor.clean_numeric_data(row.get('water_injection')),
                    gas_injection=FileProcessor.clean_numeric_data(row.get('gas_injection')),
                    gor=gor,
                    water_cut=water_cut,
                    test_method=str(row.get('test_method', '')) if pd.notna(row.get('test_method')) else None,
                    remarks=str(row.get('remarks', '')) if pd.notna(row.get('remarks')) else None,
                )
                
                db.add(production_data)
                imported_rows += 1
                
            except Exception as e:
                failed_rows += 1
                errors.append({
                    'row': index + 2,
                    'error': str(e)
                })
        
        db.commit()
        
        return BulkImportResponse(
            success=True,
            total_rows=total_rows,
            imported_rows=imported_rows,
            failed_rows=failed_rows,
            errors=errors,
            message=f"{imported_rows} رکورد داده تولید ثبت شد"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"خطا در پردازش فایل: {str(e)}")
