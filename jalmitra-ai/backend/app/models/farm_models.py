from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from ..database.db import Base

class Farmer(Base):
    __tablename__ = "farmers"
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    village = Column(String)
    district = Column(String)
    state = Column(String, default="Bihar")
    language = Column(String, default="en")
    latitude = Column(Float)
    longitude = Column(Float)
    fields = relationship("Field", back_populates="farmer")

class Field(Base):
    __tablename__ = "fields"
    id = Column(Integer, primary_key=True)
    farmer_id = Column(Integer, ForeignKey("farmers.id"))
    name = Column(String)
    land_area = Column(Float)
    land_unit = Column(String)
    soil_type = Column(String)
    crop_name = Column(String)
    sowing_date = Column(String)
    harvest_date = Column(String)
    irrigation_method = Column(String)
    last_irrigation = Column(String)
    latitude = Column(Float)
    longitude = Column(Float)
    soil_moisture = Column(Float)
    farmer = relationship("Farmer", back_populates="fields")
    activities = relationship("CropActivityLog", back_populates="field")
    media = relationship("MediaScan", back_populates="field")

class CropActivityLog(Base):
    __tablename__ = "crop_activity_logs"
    id = Column(Integer, primary_key=True)
    field_id = Column(Integer, ForeignKey("fields.id"))
    stage_name = Column(String)
    activity = Column(String)
    activity_date = Column(String)
    completed = Column(Boolean, default=False)
    field = relationship("Field", back_populates="activities")

class MediaScan(Base):
    __tablename__ = "media_scans"
    id = Column(Integer, primary_key=True)
    field_id = Column(Integer, ForeignKey("fields.id"), nullable=True)
    scan_type = Column(String)
    file_name = Column(String)
    result = Column(String)
    score = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)
    field = relationship("Field", back_populates="media")
