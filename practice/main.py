from fastapi import FastAPI,HTTPException,Depends
from pydantic import BaseModel
from fastapi.security import HTTPAuthorizationCredentials,HTTPBearer
from datetime import datetime,timedelta
from passlib.context import CryptContext
from jose import jwt,JWTError

app = FastAPI()

SECRET_KEY = "secret"
ALGORITHM = 'HS256'

security = HTTPBearer()
class User(BaseModel):
    name : str
    password : str
class Task(BaseModel):
    title :str
pwd_context = CryptContext(schemes=['bcrypt'],deprecated='auto')

users = {}
tasks = []

def hash_password(password):
    return pwd_context.hash(password)
def verify_password(plain,hashed):
    return pwd_context.verify(plain,hashed)

def create_token(data:dict):
    to_encode = data.copy()
    to_encode.update({"exp":datetime.utcnow()+timedelta(minutes=30)})
    token = jwt.encode(to_encode,SECRET_KEY,ALGORITHM)
    return {'access_token' : token}

def verify_token(token: str):
    try:
        payload = jwt.decode(token,SECRET_KEY,[ALGORITHM])
        return payload
    except:
        raise HTTPException(status_code=400,detail="invalid token")

def access_user(credential : HTTPAuthorizationCredentials = Depends(security)):
    return verify_token(credential.credentials)

@app.post('/register')
def user_register(user : User):
    if user.name in users:
        raise HTTPException(status_code=401, detail="user exists")
    users[user.name] = hash_password(user.password)
    return {"message": "user registered"}

@app.post('/login')
def user_login(user : User):
    if user.name not in users:
        raise HTTPException(status_code=400,detail="no user")
    if not verify_password(user.password,users[user.name]):
        raise HTTPException(status_code=400,detail="no matching password")
    token = create_token({"sub": user.name})
    return token

@app.post('/tasks')
def create_task(task: Task, user=Depends(access_user)):
    tasks.append({
        'title':task.title,
        'user' : user['sub']
    })
    return {"message" : "task added"}

@app.get('/tasks')
def get_tasks(user= Depends(access_user)):
    get_task = [ t for t in tasks if t['user']== user["sub"]]
    return get_task