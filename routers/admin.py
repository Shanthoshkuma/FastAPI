from pydantic import BaseModel, Field
from fastapi import FastAPI, Depends , HTTPException , status , APIRouter
from typing import Annotated
from sqlalchemy.orm import Session
from ..models import Todo
from ..database import engine, SessionLocal
from .auth import decode_JWT

router = APIRouter(
    prefix="/admin",
    tags=["admin"]
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# A way to declare things that are required for the application to work by injecting dependencies
db_dependency = Annotated[Session, Depends(get_db)]

# Dependency to get the current decoded user from the JWT token
user_dependeny = Annotated[dict, Depends(decode_JWT)]


@router.get("/todo",status_code = status.HTTP_200_OK)
async def read_all(user:user_dependeny,db:db_dependency):
    if user["role"] != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin privileges required"
        )
    return db.query(Todo).all()

@router.delete("/todos/{todo_id}",status_code=status.HTTP_204_NO_CONTENT)
async def delete_todo(user:user_dependeny,db:db_dependency,todo_id:int):
    if user is None or user['role'] !='admin':
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,detail="Admin privileges required")
    todo_model = db.query(Todo).filter(Todo.id == todo_id).first()
    if todo_model is None:
        raise HTTPException(status_code=404,detail='Todo not found')
    db.query(Todo).filter(Todo.id == todo_id).delete()
    db.commit()