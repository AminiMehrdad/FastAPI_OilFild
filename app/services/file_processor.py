# services/file_processor.py
import pandas as pd
from typing import Dict, List, Tuple, Optional
from datetime import datetime
import io
from fastapi import UploadFile, HTTPException

class FileProcessor:
    
    @staticmethod
    async def read_file(file: UploadFile) -> pd.DataFrame:
        """خواندن فایل Excel یا CSV"""
        try:
            contents = await file.read()
            
            if file.filename.endswith('.csv'):
                df = pd.read_csv(io.BytesIO(contents))
            elif file.filename.endswith(('.xlsx', '.xls')):
                df = pd.read_excel(io.BytesIO(contents))
            else:
                raise HTTPException(
                    status_code=400,
                    detail="فرمت فایل پشتیبانی نمی‌شود. فقط CSV و Excel مجاز است."
                )
            
            return df
        except Exception as e:
            raise HTTPException(
                status_code=400,
                detail=f"خطا در خواندن فایل: {str(e)}"
            )
    
    @staticmethod
    def validate_columns(df: pd.DataFrame, required_columns: List[str]) -> Tuple[bool, List[str]]:
        """اعتبارسنجی ستون‌های مورد نیاز"""
        df_columns = [col.lower().strip() for col in df.columns]
        required_columns_lower = [col.lower() for col in required_columns]
        
        missing_columns = [col for col in required_columns_lower if col not in df_columns]
        
        if missing_columns:
            return False, missing_columns
        return True, []
    
    @staticmethod
    def normalize_column_names(df: pd.DataFrame) -> pd.DataFrame:
        """نرمال‌سازی نام ستون‌ها"""
        df.columns = df.columns.str.lower().str.strip().str.replace(' ', '_')
        return df
    
    @staticmethod
    def parse_date(date_value) -> Optional[datetime]:
        """تبدیل انواع مختلف تاریخ"""
        if pd.isna(date_value):
            return None
        
        if isinstance(date_value, datetime):
            return date_value
        
        # تلاش برای parse کردن به روش‌های مختلف
        try:
            return pd.to_datetime(date_value)
        except:
            return None
    
    @staticmethod
    def sort_by_date(df: pd.DataFrame, date_column: str) -> pd.DataFrame:
        """مرتب‌سازی بر اساس تاریخ"""
        df[date_column] = pd.to_datetime(df[date_column], errors='coerce')
        df = df.sort_values(by=date_column)
        return df
    
    @staticmethod
    def clean_numeric_data(value) -> Optional[float]:
        """پاکسازی و تبدیل داده‌های عددی"""
        if pd.isna(value):
            return None
        try:
            return float(value)
        except:
            return None
