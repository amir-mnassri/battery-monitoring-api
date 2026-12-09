from sqlalchemy import Column, Integer, Float, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base
from sqlalchemy import Boolean

class User(Base):
    __tablename__ = "user"
    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String, unique=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(String, default="engineer")
class Battery(Base):
    __tablename__ = "battery"
    id = Column(Integer, primary_key=True, autoincrement=True)
    battery_code = Column(String, unique=True, nullable=False)
    nominal_capacity = Column(Float, default=2.0)
    type = Column(String, default="Li-ion 18650")
    cycles = relationship("Cycle", back_populates="battery")

class Cycle(Base):
    __tablename__ = "cycle"
    id = Column(Integer, primary_key=True, autoincrement=True)
    battery_id = Column(Integer, ForeignKey("battery.id"), nullable=False)
    cycle_index = Column(Integer, nullable=False)
    cycle_type = Column(String, nullable=False)
    ambient_temperature = Column(Float)
    capacity = Column(Float, nullable=True)
    battery = relationship("Battery", back_populates="cycles")
    measurements = relationship("Measurement", back_populates="cycle")

class Measurement(Base):
    __tablename__ = "measurement"
    id = Column(Integer, primary_key=True, autoincrement=True)
    cycle_id = Column(Integer, ForeignKey("cycle.id"), nullable=False)
    time = Column(Float)
    voltage_measured = Column(Float)
    current_measured = Column(Float)
    temperature_measured = Column(Float)
    cycle = relationship("Cycle", back_populates="measurements")

class SOHPrediction(Base):
    __tablename__ = "soh_prediction"
    id = Column(Integer, primary_key=True, autoincrement=True)
    battery_id = Column(Integer, ForeignKey("battery.id"), nullable=False)
    cycle_index = Column(Integer, nullable=False)
    soh_value = Column(Float, nullable=False)
    model_version = Column(String, default="v1")
    created_at = Column(DateTime, default=datetime.utcnow)
