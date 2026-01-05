from .utils import *
from ..routers.admin import get_db
from ..routers.auth import decode_JWT, authenticate_user,create_JWT,SCRET_KEY,ALGORITH
from jose import jwt
from datetime import timedelta 
import pytest
from fastapi import HTTPException
app.dependency_overrides[get_db] = override_get_db
app.dependency_overrides[decode_JWT] = override_get_current_user

def test_authenticate_user(test_user):
    db = TestingSessionLocal()

    authenticated_user = authenticate_user(
        test_user.username,
        '1234',
        db
    )

    assert authenticated_user is not None
    assert authenticated_user.username == test_user.username

    non_existent_user = authenticate_user("wrongpassword","1234",db)
    assert non_existent_user is False

    wrong_password_user = authenticate_user(test_user.username,"wrongpassword",db)
    assert wrong_password_user is False
    

def test_create_access_token():
    username = 'testuser'
    user_id = 1
    role = 'user'
    expires_delta = timedelta(days=1)

    token = create_JWT(username,user_id,role,expires_delta)

    decoded_token = jwt.decode(token, SCRET_KEY,ALGORITH,options={'verify_signature':False})

    assert decoded_token['sub'] == username
    assert decoded_token['id'] == user_id
    assert decoded_token['role'] == role


@pytest.mark.asyncio
async def test_get_current_user_vaild_token():
    encode = {'sub':'testuser','id':1,'role':'admin'}
    token = jwt.encode(encode,SCRET_KEY,algorithm=ALGORITH)

    user = await decode_JWT(token=token)
    assert user == {'username':'testuser','id':1,'role':'admin'}


@pytest.mark.asyncio
async def test_get_current_user_missing_payload():
    encode = {'role':'user'}
    token = jwt.encode(encode,SCRET_KEY,algorithm=ALGORITH)

    with pytest.raises(HTTPException) as excinfo:
        await decode_JWT(token=token)

    assert excinfo.value.status_code == 401
    assert excinfo.value.detail == 'Invalid token'