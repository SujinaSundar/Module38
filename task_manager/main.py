from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from database import SessionLocal
from models import UserDB, TaskDB
from schemas import User, TaskCreate
from auth import hash_password, verify_password, create_token, create_refresh_token
from dependencies import get_current_user, admin_only
from rate_limiter import limiter
from fastapi import Request
from external_api import get_weather

app = FastAPI(title="task manager API V1")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
        
@app.post('/api/v1/register')
async def register(user: User,db: Session=Depends(get_db)):
    new_user = UserDB(username = user.name,password = hash_password(user.password),role =user.role)
    db.add(new_user)
    db.commit()
    return {"msg" : "user created"}

@app.post('/api/v1/login')
@limiter.limit("5/minute")
async def login(request: Request,user :User, db : Session=Depends(get_db)):
    db_user = db.query(UserDB).filter(UserDB.username == user.name).first()
    if not db_user:
        raise HTTPException(400,"user not found") 
    if not verify_password(user.password,db_user.password):
        raise HTTPException(400, "wrong password")
    access = create_token({
        "sub" : user.name,
        "role" : db_user.role
    })
    refresh = create_refresh_token(
        {"sub" : user.name}
    )
    return {"access_token" : access, "refresh_token":refresh}

"""# 📋 Create Task (User)
@app.post("/tasks")
def create_task(task: TaskCreate,
                db: Session = Depends(get_db),
                user=Depends(get_current_user)):

    db_user = db.query(UserDB).filter(UserDB.username == user["sub"]).first()

    new_task = TaskDB(title=task.title, owner_id=db_user.id)
    db.add(new_task)
    db.commit()

    return {"message": "Task created"}"""
@app.post("/tasks")
def create_task(task: TaskCreate,
                db: Session = Depends(get_db),
                user=Depends(get_current_user)):

    db_user = db.query(UserDB).filter(UserDB.username == user["sub"]).first()

    weather = get_weather()   #fetch weather

    new_task = TaskDB(
        title=task.title,
        weather=weather,
        owner_id=db_user.id
    )

    db.add(new_task)
    db.commit()

    return {
        "message": "Task created",
        "weather": weather
    }

# Get My Tasks
@app.get("/tasks")
def get_tasks(db: Session = Depends(get_db),
              user=Depends(get_current_user)):

    db_user = db.query(UserDB).filter(UserDB.username == user["sub"]).first()

    tasks = db.query(TaskDB).filter(TaskDB.owner_id == db_user.id).all()
    return tasks


# Admin: Get All Tasks
@app.get("/admin/tasks")
def get_all_tasks(db: Session = Depends(get_db),
                  user=Depends(admin_only)):

    return db.query(TaskDB).all()


# Admin: Delete Task
@app.delete("/admin/tasks/{task_id}")
def delete_task(task_id: int,
                db: Session = Depends(get_db),
                user=Depends(admin_only)):

    task = db.query(TaskDB).filter(TaskDB.id == task_id).first()

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    db.delete(task)
    db.commit()

    return {"message": "Task deleted"}