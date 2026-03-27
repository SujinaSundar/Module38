from fastapi import FastAPI,Depends

app = FastAPI(title="Secure API",description="JWT Authentication API",version="1.0")

@app.get('/')
def home():
    return "Welcome to Fastapi"

@app.get("/hello",tags=["auth"],summary="user login")
def hello(name:str):
    return f"hello {name}"
    
    
from pydantic import BaseModel

"""@app.post('/login')
def login(user : User):
    return {"username":user.name}"""


from passlib.context import CryptContext
from jose import jwt,JWTError
from datetime import datetime,timedelta
from fastapi import HTTPException
import hashlib

pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")
def hash_password(password):
    return pwd_context.hash(password)   # ✅ FIXED


def verify_password(plain, hashed):
    return pwd_context.verify(plain, hashed) 
SECRET_KEY = "secretkey"
ALGORITHM = "HS256"

class User(BaseModel):
    name: str
    password: str

def create_token(data:dict):
    to_encode = data.copy()
    expire = datetime.utcnow()+timedelta(minutes=30)
    to_encode.update({"exp":expire})
    return jwt.encode(to_encode,SECRET_KEY,algorithm=ALGORITHM)
fake_user = {
    "username": "admin",
    "password": hash_password("1234")
}

@app.post("/login")
async def login(user: User):
    if user.name != fake_user["username"]:
        raise HTTPException(status_code=400, detail="User not found")

    if not verify_password(user.password, fake_user["password"]):
        raise HTTPException(status_code=400, detail="Wrong password")

    token = create_token({"sub": user.name})

    return {"access_token": token}


def verify_token(token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload.get("sub")
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")
    
from fastapi import Header

from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

security = HTTPBearer()
    

    
# Protected Route
@app.get("/protected",tags=["Auth"], description="Protected route with JWT")
async def protected_route(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    user = verify_token(token)

    return {"message": f"Welcome {user}!!!"}