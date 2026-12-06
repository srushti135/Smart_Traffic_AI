from datetime import datetime

from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


class Analysis(Base):
    __tablename__ = "analyses"
    id = Column(Integer, primary_key=True)
    filename = Column(String(255), nullable=False)
    media_type = Column(String(20), nullable=False)
    status = Column(String(30), default="completed")
    created_at = Column(DateTime, default=datetime.utcnow)
    duration_seconds = Column(Float, default=0)
    frame_count = Column(Integer, default=0)
    fps = Column(Float, default=0)
    total_vehicles = Column(Integer, default=0)
    car_count = Column(Integer, default=0)
    motorcycle_count = Column(Integer, default=0)
    bus_count = Column(Integer, default=0)
    truck_count = Column(Integer, default=0)
    density = Column(String(20), default="Low")
    peak_vehicles = Column(Integer, default=0)
    processed_path = Column(String(500))

    incidents = relationship("Incident", back_populates="analysis", cascade="all, delete-orphan")


class Incident(Base):
    __tablename__ = "incidents"
    id = Column(Integer, primary_key=True)
    analysis_id = Column(Integer, ForeignKey("analyses.id"), nullable=False)
    timestamp_seconds = Column(Float, default=0)
    frame_number = Column(Integer, default=0)
    incident_type = Column(String(80), default="Potential collision")
    severity = Column(String(20), default="Review")
    description = Column(Text)
    verified = Column(Boolean, default=False)
    confirmed = Column(Boolean, default=False)
    frame_path = Column(String(500))
    created_at = Column(DateTime, default=datetime.utcnow)

    analysis = relationship("Analysis", back_populates="incidents")
