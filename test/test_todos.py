from ..routers.auth import decode_JWT
from sqlalchemy import create_engine, text
from sqlalchemy.pool import StaticPool
from sqlalchemy.orm import sessionmaker
from ..database import Base 
from ..main import app
from ..routers.todos import get_db
from ..models import Todo
from fastapi import status
from .utils import *
# force our application to run in test mode 




#override the database dependency
# when we are running a test we want to use this dependency injection so we need to override the get_db function in our main app
app.dependency_overrides[get_db] = override_get_db

#overide user authentication dependency 
# we want to make sure that we just mock and fake the user whenever we are running tests 


app.dependency_overrides[decode_JWT] = override_get_current_user



def test_read_all_authenticated(test_todo):
    response = Client.get("/")
    assert response.status_code == 200
    #purpose for creating response_data variable is to verify that the data we get back from the API matches the data we expect
    response_data = response.json() == [{"complete": True,"description": "Learn FastAPI","id":1,"owner_id":1,"priority":5,"title":"api"}]

def test_read_one_authenticated(test_todo):
    response = Client.get("/todos/1")
    assert response.status_code == status.HTTP_200_OK
    response_data = response.json() == {"complete": True,"description": "Learn FastAPI","id":1,"owner_id":1,"priority":5,"title":"api"}

def test_read_one_authenticated_not_found():
    response = Client.get("/todos/999")
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() == {"detail":"Todo not found"}

def test_create_todo(test_todo):
    response_data = {
        "title": "New Todo",
        "description": "This is a new todo item",
        "priority": 3,
        "complete": False
    }

    response = Client.post("/todos/", json=response_data)
    assert response.status_code == 201

    db = TestingSessionLocal()
    model = db.query(Todo).filter(Todo.id == 2).first() # assuming this is the second todo created in the test database
    assert model.title == response_data.get("title")
    assert model.description == response_data.get("description")
    assert model.priority == response_data.get("priority")
    assert model.complete == response_data.get("complete")

def test_update_todo(test_todo):
    update_data = {
        "title": "AI",
        "description" : "Learn FastAPI",
        "priority" : 5,
        "complete" : True,
    }
    response = Client.put("/todos_update/1", json = update_data)
    assert response.status_code == status.HTTP_204_NO_CONTENT

    db = TestingSessionLocal()
    model = db.query(Todo).filter(Todo.id == 1).first()
    assert model.title == "AI"
    


def test_update_todo_not_found(test_todo):
    update_data = {
        "title": "AI",
        "description" : "Learn FastAPI",
        "priority" : 5,
        "complete" : True,
    }
    response = Client.put("/todos_update/999", json = update_data)
    assert response.status_code == 404
    assert response.json() == {"detail":"Todo not found"}

def test_delete_todo(test_todo):
    response = Client.delete("/todos_Delete/1")
    assert response.status_code == 204

    db = TestingSessionLocal()
    model = db.query(Todo).filter(Todo.id == 1).first()
    assert model is None

def test_delete_todo_not_found():
    response = Client.delete("/todos_Delete/999")
    assert response.status_code == 404
    assert response.json() == {"detail":"Todo not found"}

