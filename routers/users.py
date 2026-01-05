from pydantic import BaseModel, Field
from fastapi import FastAPI, Depends , HTTPException , status , APIRouter , Request
from typing import Annotated
from sqlalchemy.orm import Session
from ..models import Todo,users
from ..database import engine, SessionLocal
from .auth import decode_JWT
from starlette.responses import RedirectResponse
from passlib.context import CryptContext

from fastapi.templating import Jinja2Templates

from fastapi.security import OAuth2PasswordBearer

templates = Jinja2Templates(directory="TodoApp/templates")
router = APIRouter(
    prefix="/users",
    tags=["users"]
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

bcrypt_context  =CryptContext(schemes=["bcrypt"],deprecated="auto")


####HTML PAGES

@router.get("/change_pass")
async def render_change_password(request:Request):
    token = request.cookies.get("access_token")
    if not token:
        return RedirectResponse(url="/auth/login-page",status_code=status.HTTP_302_FOUND)

    user = await decode_JWT(token)

    if not user:
        return RedirectResponse(url="/auth/login-page",status_code=status.HTTP_302_FOUND)
    
    return templates.TemplateResponse("edit-user-password.html",{"request": request})




### API
@router.get("/",status_code = status.HTTP_200_OK)
async def read_users(user:user_dependeny,db: db_dependency):
    if user is None:
        raise HTTPException(status_code=401,detail="user failed")
    return db.query(users).filter(users.id == user.get("id")).first()

class changePasswordRequest(BaseModel):

    old_password:str
    new_password:str = Field(min_length=6)


oauth2_bearer = OAuth2PasswordBearer(tokenUrl="/auth/token")
async def get_current_user(
    token: str = Depends(oauth2_bearer)
):
    return await decode_JWT(token)

user_dependency = Annotated[dict, Depends(get_current_user)]

@router.put("/change_password",status_code=status.HTTP_204_NO_CONTENT)
async def user_password(user:user_dependency,db:db_dependency,user_pass:changePasswordRequest):
    if user is None:
        raise HTTPException(status_code=401,detail="user failed")
    user_model = db.query(users).filter(users.id == user.get("id")).first()
    if not bcrypt_context.verify(user_pass.old_password, user_model.hashed_password):
        raise HTTPException(status_code=400,detail="Old password is incorrect")

    user_model.hashed_password=bcrypt_context.hash(user_pass.new_password)
    db.add(user_model)
    db.commit()

@router.put("/change_number/{ph_no}",status_code = status.HTTP_204_NO_CONTENT)
async def update_phonenumber(user:user_dependency,db:db_dependency,ph_no:str):

    if user is None:
        raise HTTPException(status_code=401,detail="user failed")
    user_model = db.query(users).filter(users.id==user.get("id")).first()
    if user_model is None:
        raise HTTPException(status_code=404,detail="User not found")
    user_model.phone_number = ph_no
    db.add(user_model)
    db.commit()