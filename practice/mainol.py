from fastapi import FastAPI,HTTPException,Depends
from pydantic import BaseModel
from fastapi.security import HTTPAuthorizationCredentials,HTTPBearer
from jose import jwt,JWTError
from passlib.context import CryptContext
from datetime import datetime,timedelta


app = FastAPI()

SECRET_KEY = "secret"
ALGORITHM = "HS256"

security = HTTPBearer()
pwd_context = CryptContext(schemes=['bcrypt'],deprecated = 'auto')

users = {}
task = []

class User(BaseModel):
    name : str
    password : str
class Task(BaseModel):
    title : str
    
def hash_password(password):
    return pwd_context.hash(password)

def verify_password(plain,hash):
    return pwd_context.verify(plain,hash)

def create_token(data:dict):
    to_encode = data.copy()
    to_encode.update({'exp':datetime.utcnow()+timedelta(minutes=30)})
    token = jwt.encode(to_encode,SECRET_KEY,ALGORITHM)
    return {'access_token':token}

def verify_token(token:str):
    try:
        payload = jwt.decode(token,SECRET_KEY,[ALGORITHM])
        return payload
    except:
        raise HTTPException(status_code=401,detail="invalid token")
def current_user(credential: HTTPAuthorizationCredentials=Depends(security)):
    return verify_token(credential.credentials)
@app.get("/")
def home():
    return "hi"
@app.post('/register')
def user_register(user:User):
    if user.name in users:
        raise HTTPException(status_code=400,detail="user exist")
    users[user.name] = hash_password(user.password)
    return {"msg":"user registered"}

@app.post('/login')
def user_login(user:User):
     if user.name not in users:
        raise HTTPException(status_code=400,detail="user not found")
     if not verify_password(user.password,users[user.name]):
         raise HTTPException(status_code=400, detail = "password wrong")
     token = create_token({"sub" : user.name})
     return token

@app.post('/tasks')
def add_task(tasks:Task,user=Depends(current_user)):
    task.append({
        "title":tasks.title,
        "user":user['sub']
    })
    return {"message" : "Task created"}

@app.get('/tasks')
def get_task(user=Depends(current_user)):
    tasks_retrieve = [t for t in task if t["user"]==user["sub"]]
    return tasks_retrieve


    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    

  