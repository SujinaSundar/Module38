from passlib.context import CryptContext
from jose import jwt,JWTError
from datetime import datetime,timedelta
from fastapi import HTTPException

pwd_context = CryptContext(schemes=['bcrypt'],deprecated = 'auto')

def hash_password(password):
    return pwd_context.hash(password)
def verify_password(plain,hashed):
    return pwd_context.verify(plain,hashed)

SECRET_KEY = "secret_key"
ALGORITHM = "HS256"

def create_token(data : dict):
    data.update({"exp":datetime.utcnow()+timedelta(minutes=30)})
    return jwt.encode(data,SECRET_KEY,ALGORITHM)
def create_refresh_token(data:dict):
    data.update({'exp':datetime.utcnow()+timedelta(days=7)})
    return jwt.encode(data,SECRET_KEY,ALGORITHM)
def verify_token(token:str):
    try:
        payload = jwt.decode(token,SECRET_KEY,[ALGORITHM])
        return payload
    except JWTError:
        raise HTTPException(status_code=401,detail="invalid token")
    