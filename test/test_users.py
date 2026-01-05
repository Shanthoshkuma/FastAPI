from .utils import *
from ..routers.users import get_db
from ..routers.auth import decode_JWT
from fastapi import status

app.dependency_overrides[get_db] = override_get_db
app.dependency_overrides[decode_JWT] = override_get_current_user


def test_return_user(test_user):
    response = Client.get("/users")
    assert response.status_code == status.HTTP_200_OK
    # NEED TO CREATE A FIXTURE FOR USER IN UTILS
    assert response.json()['username'] == "codingwithshan"
    assert response.json()['first_name'] == "shan"

def test_change_password(test_user):
    response_data = {
        "old_password": "testpassword",
    "new_password": "newpassword"
    }
    response = Client.put("/users/change_password",json = response_data)
    assert response.status_code == status.HTTP_400_BAD_REQUEST


def test_change_password_invalid(test_user):
    response_data = {
         "old_password": "wrongpassword",
        "new_password": "newpassword"
    }
    response = Client.put("/users/change_password",json = response_data)
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert response.json() == {"detail":"Old password is incorrect"}

def test_change_phone_number(test_user):
    response = Client.put("/users/change_number/9361963528")
    assert response.status_code == status.HTTP_204_NO_CONTENT

