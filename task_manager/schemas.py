from pydantic import BaseModel
class User(BaseModel):
    name : str
    password : str
    role : str = "user"
class TaskCreate(BaseModel):
    title : str