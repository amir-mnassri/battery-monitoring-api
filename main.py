from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from sqlalchemy import func
from jose import JWTError
from typing import List

from database import engine, get_db, Base
import models
import schemas
from auth import verify_password, create_access_token, decode_access_token
from ml_service import predict_soh, detect_anomaly
from sqlalchemy import func
import os
print("=== DB CONFIG ===")
print(f"DB_HOST: {os.environ.get('DB_HOST', 'NOT SET')}")
print(f"DB_USER: {os.environ.get('DB_USER', 'NOT SET')}")
print(f"DB_NAME: {os.environ.get('DB_NAME', 'NOT SET')}")
print(f"DB_PORT: {os.environ.get('DB_PORT', 'NOT SET')}")
print("=================")
try:
    Base.metadata.create_all(bind=engine)
    print("=== Tables OK ===")
except Exception as e:
    print(f"=== DB Warning: {e} ===")
    print("=== Continuing startup... ===")
app = FastAPI(title="Battery Monitoring API", version="1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "https://battery-dashboard-50ss.onrender.com"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")


def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    try:
        payload = decode_access_token(token)
        username = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401, detail="Token invalide")
    except JWTError:
        raise HTTPException(status_code=401, detail="Token invalide ou expiré")

    user = db.query(models.User).filter(models.User.username == username).first()
    if user is None:
        raise HTTPException(status_code=401, detail="Utilisateur introuvable")
    return user


@app.get("/")
def root():
    return {"message": "Battery Monitoring API - Semaine 4"}


@app.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.username == form_data.username).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Identifiants incorrects")

    token = create_access_token({"sub": user.username, "role": user.role})
    return {"access_token": token, "token_type": "bearer"}


@app.get("/batteries", response_model=List[schemas.BatteryOut])
def get_batteries(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    return db.query(models.Battery).all()


@app.get("/batteries/{battery_id}", response_model=schemas.BatteryOut)
def get_battery(
    battery_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    battery = db.query(models.Battery).filter(models.Battery.id == battery_id).first()
    if not battery:
        raise HTTPException(status_code=404, detail="Battery not found")
    return battery


@app.get("/batteries/{battery_id}/cycles", response_model=List[schemas.CycleOut])
def get_cycles_for_battery(
    battery_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    return db.query(models.Cycle).filter(models.Cycle.battery_id == battery_id).all()


@app.get("/cycles/{cycle_id}/measurements", response_model=List[schemas.MeasurementOut])
def get_measurements_for_cycle(
    cycle_id: int,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    return (
        db.query(models.Measurement)
        .filter(models.Measurement.cycle_id == cycle_id)
        .offset(skip)
        .limit(min(limit, 1000))
        .all()
    )


@app.get("/batteries/{battery_id}/soh", response_model=List[schemas.SOHPredictionOut])
def get_soh_for_battery(
    battery_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    return db.query(models.SOHPrediction).filter(models.SOHPrediction.battery_id == battery_id).all()


@app.get("/batteries/{battery_id}/soh/latest", response_model=schemas.SOHPredictionOut)
def get_latest_soh(
    battery_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    latest = (
        db.query(models.SOHPrediction)
        .filter(models.SOHPrediction.battery_id == battery_id)
        .order_by(models.SOHPrediction.cycle_index.desc())
        .first()
    )
    if not latest:
        raise HTTPException(status_code=404, detail="No SOH data found for this battery")
    return latest


@app.get("/batteries/{battery_id}/stats")
def get_battery_stats(
    battery_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    battery = db.query(models.Battery).filter(models.Battery.id == battery_id).first()
    if not battery:
        raise HTTPException(status_code=404, detail="Battery not found")

    cycle_count = db.query(func.count(models.Cycle.id)).filter(
        models.Cycle.battery_id == battery_id
    ).scalar()

    stats = (
        db.query(
            func.avg(models.Measurement.temperature_measured).label("avg_temperature"),
            func.max(models.Measurement.temperature_measured).label("max_temperature"),
            func.avg(models.Measurement.voltage_measured).label("avg_voltage"),
        )
        .join(models.Cycle, models.Measurement.cycle_id == models.Cycle.id)
        .filter(models.Cycle.battery_id == battery_id)
        .first()
    )

    return {
        "battery_id": battery_id,
        "cycle_count": cycle_count,
        "avg_temperature": round(stats.avg_temperature, 2) if stats.avg_temperature else None,
        "max_temperature": round(stats.max_temperature, 2) if stats.max_temperature else None,
        "avg_voltage": round(stats.avg_voltage, 3) if stats.avg_voltage else None,
    }


@app.get("/batteries/{battery_id}/cycle-stats")
def get_cycle_stats(
    battery_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    results = (
        db.query(
            models.Cycle.cycle_index.label("cycle_index"),
            func.avg(models.Measurement.temperature_measured).label("avg_temperature"),
            func.avg(models.Measurement.voltage_measured).label("avg_voltage"),
        )
        .join(models.Measurement, models.Measurement.cycle_id == models.Cycle.id)
        .filter(models.Cycle.battery_id == battery_id)
        .group_by(models.Cycle.cycle_index)
        .order_by(models.Cycle.cycle_index)
        .all()
    )
    return [
        {
            "cycle_index": r.cycle_index,
            "avg_temperature": round(r.avg_temperature, 2) if r.avg_temperature else None,
            "avg_voltage": round(r.avg_voltage, 3) if r.avg_voltage else None,
        }
        for r in results
    ]
def compute_cycle_features(battery_id: int, cycle_index: int, db: Session):
    result = (
        db.query(
            func.avg(models.Measurement.voltage_measured).label("voltage_mean"),
            func.min(models.Measurement.voltage_measured).label("voltage_min"),
            func.max(models.Measurement.voltage_measured).label("voltage_max"),
            func.stddev(models.Measurement.voltage_measured).label("voltage_std"),
            func.avg(models.Measurement.current_measured).label("current_mean"),
            func.stddev(models.Measurement.current_measured).label("current_std"),
            func.avg(models.Measurement.temperature_measured).label("temperature_mean"),
            func.max(models.Measurement.temperature_measured).label("temperature_max"),
            func.max(models.Measurement.time).label("duration"),
        )
        .join(models.Cycle, models.Measurement.cycle_id == models.Cycle.id)
        .filter(models.Cycle.battery_id == battery_id, models.Cycle.cycle_index == cycle_index)
        .first()
    )
    if result is None or result.voltage_mean is None:
        return None
    return {
        "voltage_mean": result.voltage_mean,
        "voltage_min": result.voltage_min,
        "voltage_max": result.voltage_max,
        "voltage_std": result.voltage_std,
        "current_mean": result.current_mean,
        "current_std": result.current_std,
        "temperature_mean": result.temperature_mean,
        "temperature_max": result.temperature_max,
        "duration": result.duration,
    }
@app.get("/batteries/{battery_id}/cycles/{cycle_index}/predict-soh")
def predict_soh_for_cycle(
    battery_id: int,
    cycle_index: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    features = compute_cycle_features(battery_id, cycle_index, db)
    if features is None:
        raise HTTPException(status_code=404, detail="Cycle introuvable ou sans mesures")

    predicted_soh = predict_soh(features)
    is_anomaly = detect_anomaly(features)

    return {
        "battery_id": battery_id,
        "cycle_index": cycle_index,
        "predicted_soh": round(predicted_soh, 4),
        "is_anomaly": is_anomaly,
    }
@app.get("/batteries/{battery_id}/anomalies")
def get_anomalies_for_battery(
    battery_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    cycles = (
        db.query(models.Cycle.cycle_index)
        .filter(models.Cycle.battery_id == battery_id, models.Cycle.cycle_type == "discharge")
        .all()
    )

    anomalies = []
    for (cycle_index,) in cycles:
        features = compute_cycle_features(battery_id, cycle_index, db)
        if features and detect_anomaly(features):
            anomalies.append(cycle_index)

    return {"battery_id": battery_id, "anomaly_cycles": anomalies, "count": len(anomalies)}
# Test protection branche
