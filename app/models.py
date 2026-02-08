from sqlalchemy import Column, Integer, String, Float, Date, DateTime, ForeignKey, Enum, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

Base = declarative_base()

class WellType(str, enum.Enum):
    PRODUCTION = "production"
    INJECTION = "injection"

class OilField(Base):
    __tablename__ = "oil_fields"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, unique=True, index=True)
    location = Column(String(500), nullable=True)
    description = Column(String(1000), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    wells = relationship("Well", back_populates="oil_field", cascade="all, delete-orphan")

class Well(Base):
    __tablename__ = "wells"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, unique=True, index=True)
    oil_field_id = Column(Integer, ForeignKey("oil_fields.id"), nullable=False)
    well_type = Column(Enum(WellType), nullable=False)
    
    # Optional fields
    location_in_field = Column(String(500), nullable=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    elevation = Column(Float, nullable=True)
    spud_date = Column(Date, nullable=True)
    completion_date = Column(Date, nullable=True)
    current_status = Column(String(100), nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    oil_field = relationship("OilField", back_populates="wells")
    operational_data = relationship("OperationalData", back_populates="well", cascade="all, delete-orphan")
    production_data = relationship("ProductionData", back_populates="well", cascade="all, delete-orphan")

class OperationalData(Base):
    __tablename__ = "operational_data"
    
    id = Column(Integer, primary_key=True, index=True)
    well_id = Column(Integer, ForeignKey("wells.id"), nullable=False, index=True)
    record_date = Column(Date, nullable=False, index=True)
    
    # Operational parameters
    onstream_hours = Column(Float, nullable=True)  # ساعات عملیاتی
    well_status = Column(String(50), nullable=True)  # وضعیت چاه (باز/بسته)
    
    # Downhole measurements
    downhole_pressure = Column(Float, nullable=True)  # psi
    downhole_temperature = Column(Float, nullable=True)  # °F or °C
    
    # Wellhead measurements
    wellhead_temperature = Column(Float, nullable=True)  # °F or °C
    wellhead_pressure = Column(Float, nullable=True)  # psi
    
    # Choke data
    choke_size = Column(Float, nullable=True)  # size in inches or mm
    choke_size_percent = Column(Float, nullable=True)  # 0-100%
    choke_pressure = Column(Float, nullable=True)  # psi
    dp_choke = Column(Float, nullable=True)  # Differential pressure across choke
    
    # Additional fields
    remarks = Column(String(1000), nullable=True)
    data_quality = Column(String(50), nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    well = relationship("Well", back_populates="operational_data")
    
    # Composite unique constraint
    __table_args__ = (
        {'schema': None},
    )

class ProductionData(Base):
    __tablename__ = "production_data"
    
    id = Column(Integer, primary_key=True, index=True)
    well_id = Column(Integer, ForeignKey("wells.id"), nullable=False, index=True)
    record_date = Column(Date, nullable=False, index=True)
    
    # Production data for production wells
    oil_production = Column(Float, nullable=True)  # barrels per day
    gas_production = Column(Float, nullable=True)  # MCF or SCF per day
    water_production = Column(Float, nullable=True)  # barrels per day
    
    # Injection data for injection wells
    water_injection = Column(Float, nullable=True)  # barrels per day
    gas_injection = Column(Float, nullable=True)  # MCF per day
    
    # Calculated fields
    gor = Column(Float, nullable=True)  # Gas-Oil Ratio
    water_cut = Column(Float, nullable=True)  # Water cut percentage
    
    # Additional fields
    test_method = Column(String(100), nullable=True)
    remarks = Column(String(1000), nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    well = relationship("Well", back_populates="production_data")
