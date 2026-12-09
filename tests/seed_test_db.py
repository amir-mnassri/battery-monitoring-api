import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import Base, engine, SessionLocal
from models import User
from auth import hash_password, verify_password

Base.metadata.create_all(bind=engine)

db = SessionLocal()
existing = db.query(User).filter(User.username == "testuser").first()
if not existing:
    hashed = hash_password("test-password-123")
    user = User(
        username="testuser",
        hashed_password=hashed,
        role="engineer"
    )
    db.add(user)
    db.commit()
    print(f"Utilisateur cree: {user.username}, hash: {hashed[:20]}...")
else:
    print(f"Utilisateur deja existant: {existing.username}")

check = db.query(User).filter(User.username == "testuser").first()
print(f"Verification: user={check.username if check else None}")
if check:
    print(f"verify_password test: {verify_password('test-password-123', check.hashed_password)}")

db.close()
