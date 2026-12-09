from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class BatteryOut(BaseModel):
    id: int
    battery_code: str
    nominal_capacity: float
    type: str

    class Config:
        from_attributes = True  # permet de convertir un objet SQLAlchemy en schéma Pydantic


class CycleOut(BaseModel):
    id: int
    battery_id: int
    cycle_index: int
    cycle_type: str
    ambient_temperature: Optional[float]
    capacity: Optional[float]

    class Config:
        from_attributes = True


class MeasurementOut(BaseModel):
    id: int
    cycle_id: int
    time: Optional[float]
    voltage_measured: Optional[float]
    current_measured: Optional[float]
    temperature_measured: Optional[float]

    class Config:
        from_attributes = True


from typing import Optional

class SOHPredictionOut(BaseModel):
    id: int
    battery_id: int
    cycle_index: int
    soh_value: float
    model_version: str
    created_at: Optional[datetime] = None   # <-- accepte NULL

    class Config:
        from_attributes = True
