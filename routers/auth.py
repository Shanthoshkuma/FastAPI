from fastapi import FastAPI, APIRouter,Depends, status, HTTPException   , Request
from typing import Annotated
from sqlalchemy.orm import Session
from ..models import users
from pydantic import BaseModel
from passlib.context import CryptContext
from ..database import SessionLocal
from jose import jwt , JWTError
from datetime import timedelta , datetime , timezone
from fastapi.templating import Jinja2Templates
#OAuth to password form is a specail kind of form that is used to send username and password to the server
from fastapi.security import OAuth2PasswordRequestForm , OAuth2PasswordBearer
router = APIRouter(
    prefix="/auth",
    tags=["auth"]
)

SCRET_KEY = "ac6589e12bb2720c8e50831738d77b9b6b6d14d016a68b53eb347a9c2db78560"
ALGORITH = "HS256"



bcrypt_context  =CryptContext(schemes=["bcrypt"],deprecated="auto")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]

templates = Jinja2Templates(directory="TodoApp/templates")

###front pages ####
@router.get("/login-page")
def render_login_page(request:Request):
    return templates.TemplateResponse("login.html",{"request":request})

@router.get("/register-page")
def render_register_page(request:Request):
    return templates.TemplateResponse("register.html",{"request":request})


class createUserRequest(BaseModel):
    username:str
    email:str
    first_name:str
    last_name:str
    password:str
    role:str
    phone_number: str

###endpoints
def authenticate_user(username:str,password:str,db):
    user = db.query(users).filter(users.username==username).first()
    if not user:
        return False
    if not bcrypt_context.verify(password,user.hashed_password):
        return False
    return user

@router.post("/",status_code = status.HTTP_201_CREATED)
async def authenticate(db:db_dependency,create_user_request: createUserRequest ):
    create_user = users(
        username=create_user_request.username,
        email=create_user_request.email,
        first_name=create_user_request.first_name,
        last_name=create_user_request.last_name,
        hashed_password=bcrypt_context.hash(create_user_request.password),
        role=create_user_request.role,
        phone_number = create_user_request.phone_number
    )

    db.add(create_user)
    db.commit()

    return create_user

# Injecting OAuth2PasswordRequestForm dependency 
OAuth2FormDependency = Annotated[OAuth2PasswordRequestForm, Depends()]
@router.post("/token")
async def login_for_access_token(form_data:OAuth2FormDependency, db:db_dependency):
    user = authenticate_user(form_data.username,form_data.password,db)
    if not user:    
       raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="Invalid token")
    
    token = create_JWT(user.username,user.id, user.role,timedelta(minutes=20))
    return {
        "access_token": token,
        "token_type": "bearer"
    }


# Function to encode JWT token
def create_JWT(username:str ,user_id:int ,role:str, expiry_delta:timedelta):
    encode = {"sub":username,"id":user_id,"role":role} #payload
    expires = datetime.now(timezone.utc) + expiry_delta
    encode.update({"exp":expires})
    return jwt.encode(encode,SCRET_KEY,algorithm=ALGORITH)

#function to decode JWT token

# this contains the token sent by the client
oauth2_bearer = OAuth2PasswordBearer(tokenUrl="auth/token") 

#decode_JWT_dependency = Annotated[str,Depends(oauth2_bearer)]
#async def decode_JWT(token:decode_JWT_dependency):

#async def decode_JWT(token: str = Depends(oauth2_bearer)):
async def decode_JWT(token: str):
    try:
        payload = jwt.decode(token,SCRET_KEY,algorithms=[ALGORITH])
        username: str = payload.get("sub")
        user_id: int = payload.get("id")
        user_role: str = payload.get("role")
        if username is None or user_id is None or user_role is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="Invalid token")

        return {"username":username,"id":user_id,"role":user_role}

    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="Invalid token")