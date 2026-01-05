from pydantic import BaseModel, Field
from fastapi import Depends, HTTPException, status, APIRouter, Request
from typing import Annotated
from sqlalchemy.orm import Session
from fastapi.templating import Jinja2Templates
from fastapi.security import OAuth2PasswordBearer
from starlette.responses import RedirectResponse

from ..models import Todo
from ..database import SessionLocal
from .auth import decode_JWT

# --------------------------------------------------
router = APIRouter(prefix="/todos")
templates = Jinja2Templates(directory="TodoApp/templates")

# --------------------------------------------------
# DB Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]

# --------------------------------------------------
# Schema
class TodoCreateRequest(BaseModel):
    title: str = Field(min_length=3)
    description: str = Field(min_length=3, max_length=100)
    priority: int = Field(gt=0, lt=6)
    complete: bool

# --------------------------------------------------
# Helpers
def redirect_to_login():
    return RedirectResponse(
        url="/auth/login-page",
        status_code=status.HTTP_302_FOUND
    )

# --------------------------------------------------
# HTML PAGE (COOKIE AUTH)
@router.get("/todo-page")
async def get_current_user_from_cookie(request: Request):
    token = request.cookies.get("access_token")
    if not token:
        return redirect_to_login()

    user = await decode_JWT(token)
    if not user:
        return redirect_to_login()

    db = SessionLocal()
    todos = db.query(Todo).filter(
        Todo.owner_id == user.get("id")
    ).all()
    db.close()

    return templates.TemplateResponse(
        "todos.html",
        {"request": request, "todos": todos, "user": user}
    )


@router.get("/add-todo-page")
async def render_todo_page(request: Request):
    try:

        token = request.cookies.get("access_token")
        if not token:
            return redirect_to_login()

        user = await decode_JWT(token)
        if not user:
            return redirect_to_login()

        
        return templates.TemplateResponse("add-todo.html",{"request":request,"user":user})
    
    except:
        return redirect_to_login()


@router.get("/edit-todo-page/{todo_id}")
async def render_edit_todo_page(request:Request, todo_id:int,db:db_dependency):
    try:
        user = await decode_JWT(request.cookies.get('access_token'))
        if user is None:
            return redirect_to_login()
        
        todo = db.query(Todo).filter(Todo.id == todo_id).first()

        return templates.TemplateResponse("edit-todo.html",{"request":request,"todo":todo,"user":user})
    
    except:
        return redirect_to_login()
# --------------------------------------------------
# HEADER AUTH (API)
oauth2_bearer = OAuth2PasswordBearer(tokenUrl="/auth/token")

async def get_current_user_from_header(
    token: str = Depends(oauth2_bearer)
):
    user = await decode_JWT(token)
    if not user:
        raise HTTPException(status_code=401, detail="Authentication failed")
    return user

# --------------------------------------------------
# API ENDPOINTS

@router.get("/")
async def read_all(db: db_dependency,user: dict = Depends(get_current_user_from_header)):
    return db.query(Todo).filter(Todo.owner_id == user.get("id")).all()

@router.get("/{todo_id}", status_code=status.HTTP_200_OK)
async def get_by_id(
    todo_id: int,
    db: db_dependency,
    user: dict = Depends(get_current_user_from_header)
):
    todo = db.query(Todo).filter(
        Todo.id == todo_id,
        Todo.owner_id == user.get("id")
    ).first()

    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")

    return todo

@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_todo(
    todo_request: TodoCreateRequest,
    db: db_dependency,
    user: dict = Depends(get_current_user_from_header)
):
    todo = Todo(
        **todo_request.model_dump(),
        owner_id=user.get("id")
    )
    db.add(todo)
    db.commit()
    return todo

@router.put("/todos_update/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
async def update_todo(
    todo_id: int,
    todo_request: TodoCreateRequest,
    db: db_dependency,
    user: dict = Depends(get_current_user_from_header)
):
    todo = db.query(Todo).filter(
        Todo.id == todo_id,
        Todo.owner_id == user.get("id")
    ).first()

    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")

    todo.title = todo_request.title
    todo.description = todo_request.description
    todo.priority = todo_request.priority
    todo.complete = todo_request.complete

    db.commit()
    return todo

@router.delete("/todos_Delete/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delte_todo(
    todo_id: int,
    db: db_dependency,
    user: dict = Depends(get_current_user_from_header)
):
    todo = db.query(Todo).filter(
        Todo.id == todo_id,
        Todo.owner_id == user.get("id")
    ).first()

    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")

    db.delete(todo)
    db.commit()
