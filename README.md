# Battery Monitoring API

![Tests](https://github.com/amir-mnassri/battery-monitoring-api/actions/workflows/tests.yml/badge.svg)

REST API for a predictive-maintenance platform for lithium-ion batteries, built on the NASA Battery Dataset.
It serves battery, cycle and measurement data, tracks State of Health (SOH), predicts SOH with a machine-learning model and flags abnormal cycles.

## Stack

| Layer | Technology |
|---|---|
| API | FastAPI, Pydantic |
| Database | PostgreSQL, SQLAlchemy |
| Authentication | JWT (python-jose), bcrypt password hashing |
| Machine learning | XGBoost (SOH regression), Isolation Forest (anomaly detection), scikit-learn |
| Packaging and deployment | Docker, Render |
| CI | GitHub Actions: PostgreSQL 15 service, seeded test database, pytest |

## Endpoints

| Method | Path | Description |
|---|---|---|
| POST | `/login` | Returns a JWT access token |
| GET | `/batteries` | Lists batteries |
| GET | `/batteries/{id}` | Battery details |
| GET | `/batteries/{id}/cycles` | Cycles of a battery |
| GET | `/cycles/{id}/measurements` | Measurements of a cycle |
| GET | `/batteries/{id}/soh` and `/soh/latest` | SOH history and latest value |
| GET | `/batteries/{id}/stats` and `/cycle-stats` | Aggregated statistics |
| GET | `/batteries/{id}/cycles/{n}/predict-soh` | SOH predicted by the model |
| GET | `/batteries/{id}/anomalies` | Cycles flagged as anomalous |

Interactive documentation is available at `/docs` once the server is running.

## Run locally

1. Create a PostgreSQL database and copy `.env.example` to `.env`, then fill in `SECRET_KEY` and `DATABASE_URL`.
2. Install and start:

```bash
pip install -r requirements.txt
uvicorn main:app --reload
```

3. Or with Docker:

```bash
docker build -t battery-api .
docker run -p 10000:10000 --env-file .env battery-api
```

The trained model files are not included, see `models/README.md`.

## Tests

```bash
python tests/seed_test_db.py
pytest tests/ -v
```

The CI workflow in `.github/workflows/tests.yml` runs the same steps on every push and pull request against a PostgreSQL 15 service container.

## Configuration

| Variable | Purpose |
|---|---|
| `SECRET_KEY` | JWT signing key. If unset, a random temporary key is generated at startup |
| `DATABASE_URL` | Database connection string (or `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`, `DB_NAME`) |

## Related

The web dashboard that consumes this API lives in a separate repository.
