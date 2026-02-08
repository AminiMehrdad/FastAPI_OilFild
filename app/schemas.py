from pydantic import BaseModel, Field, validator
from typing import Optional, List
from datetime import date, datetime
from enum import Enum

class WellTypeEnum(str, Enum):
    production = "production"
    injection = "injection"

# OilField Schemas
class OilFieldBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    location: Optional[str] = None
    description: Optional[str] = None

class OilFieldCreate(OilFieldBase):
    pass

class OilFieldUpdate(BaseModel):
    name: Optional[str] = None
    location: Optional[str] = None
    description: Optional[str] = None

class OilFieldResponse(OilFieldBase):
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# Well Schemas
class WellBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    oil_field_id: int
    well_type: WellTypeEnum
    location_in_field: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    elevation: Optional[float] = None
    spud_date: Optional[date] = None
    completion_date: Optional[date] = None
    current_status: Optional[str] = None

class WellCreate(WellBase):
    pass

class WellUpdate(BaseModel):
    name: Optional[str] = None
    oil_field_id: Optional[int] = None
    well_type: Optional[WellTypeEnum] = None
    location_in_field: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    current_status: Optional[str] = None

class WellResponse(WellBase):
    id: int
    created_at: datetime
    updated_at: datetime
    oil_field: OilFieldResponse
    
    class Config:
        from_attributes = True

# Operational Data Schemas
class OperationalDataBase(BaseModel):
    well_id: int
    record_date: date
    onstream_hours: Optional[float] = Field(None, ge=0, le=24)
    well_status: Optional[str] = None
    downhole_pressure: Optional[float] = Field(None, ge=0)
    downhole_temperature: Optional[float] = None
    wellhead_temperature: Optional[float] = None
    wellhead_pressure: Optional[float] = Field(None, ge=0)
    choke_size: Optional[float] = Field(None, ge=0)
    choke_size_percent: Optional[float] = Field(None, ge=0, le=100)
    choke_pressure: Optional[float] = Field(None, ge=0)
    dp_choke: Optional[float] = None
    remarks: Optional[str] = None
    data_quality: Optional[str] = None

class OperationalDataCreate(OperationalDataBase):
    pass

class OperationalDataResponse(OperationalDataBase):
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# Production Data Schemas
class ProductionDataBase(BaseModel):
    well_id: int
    record_date: date
    oil_production: Optional[float] = Field(None, ge=0)
    gas_production: Optional[float] = Field(None, ge=0)
    water_production: Optional[float] = Field(None, ge=0)
    water_injection: Optional[float] = Field(None, ge=0)
    gas_injection: Optional[float] = Field(None, ge=0)
    gor: Optional[float] = Field(None, ge=0)
    water_cut: Optional[float] = Field(None, ge=0, le=100)
    test_method: Optional[str] = None
    remarks: Optional[str] = None

class ProductionDataCreate(ProductionDataBase):
    pass

class ProductionDataResponse(ProductionDataBase):
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# Bulk Import Schemas
class BulkImportResponse(BaseModel):
    success: bool
    total_rows: int
    imported_rows: int
    failed_rows: int
    errors: List[dict] = []
    message: str
