from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from database import SessionLocal
from models import UserDB
from schemas import User, TokenResponse
from auth import hash_password, verify_password, create_token, verify_token

from fastapi import FastAPI

app = FastAPI(
    title="Secure FastAPI",
    description="JWT + Database Integration",
    version="1.0"
)
from models import Base
from database import engine

Base.metadata.create_all(bind=engine)
# ---------------- DB Dependency ----------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ---------------- Security ----------------
security = HTTPBearer()

# ---------------- Routes ----------------

@app.get("/")
def home():
    return {"message": "API running "}


# Register
@app.post("/register")
async def register(user: User, db: Session = Depends(get_db)):
    existing = db.query(UserDB).filter(UserDB.username == user.name).first()

    if existing:
        raise HTTPException(status_code=400, detail="User already exists")

    hashed = hash_password(user.password)
    new_user = UserDB(username=user.name, password=hashed)

    db.add(new_user)
    db.commit()

    return {"message": "User created successfully"}


# Login
@app.post("/login", response_model=TokenResponse)
async def login(user: User, db: Session = Depends(get_db)):

    db_user = db.query(UserDB).filter(UserDB.username == user.name).first()

    if not db_user:
        raise HTTPException(status_code=400, detail="User not found")

    if not verify_password(user.password, db_user.password):
        raise HTTPException(status_code=400, detail="Wrong password")

    #token = create_token({"sub": user.name})
    token = create_token({
    "sub": user.name,
    "role": db_user.role   # 🔥 add role
            })

    return {"access_token": token}

def admin_only(data=Depends(verify_token)):
    if data["role"] != "admin":
        raise HTTPException(status_code=403, detail="Admin only")
    return data

@app.get("/admin")
def admin_route(data=Depends(admin_only)):
    return {"message": "Welcome Admin 🔥"}
# Protected Route
@app.get("/protected")
async def protected(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    user = verify_token(token)

    return {"message": f"Welcome {user} 🔐"}