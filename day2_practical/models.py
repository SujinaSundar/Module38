from sqlalchemy import Column,String,Integer
from sqlalchemy.orm import declarative_base
from database import engine

Base = declarative_base()
class UserDB(Base):
    __tablename__ = "users" #Creates table:users
    id = Column(Integer,primary_key=True,unique=True)
    username = Column(String,unique=True)
    password = Column(String)
    role = Column(String,default="admin") #role based 
    Base.metadata.create_all(bind=engine) #Creates table in database
   