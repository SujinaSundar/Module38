from sqlalchemy import Column,String,Integer,ForeignKey
from sqlalchemy.orm import declarative_base,relationship
from database import engine

Base = declarative_base()

class UserDB(Base):
    __tablename__ = "users"
    id = Column(Integer,primary_key=True)
    username = Column(String,unique=True)
    password = Column(String)
    role = Column(String,default="user")
    
    tasks = relationship("TaskDB", backref="owner")

class TaskDB(Base):
    __tablename__ = "tasks"
    id = Column(Integer,primary_key=True)
    title = Column(String)
    weather = Column(String) 
    owner_id = Column(Integer,ForeignKey("users.id"))

Base.metadata.create_all(bind=engine)