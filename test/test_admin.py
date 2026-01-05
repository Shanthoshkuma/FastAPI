from .utils import *
from ..routers.admin import get_db
from ..routers.auth import decode_JWT
from fastapi import status
from ..models import Todo

app.dependency_overrides[get_db] = override_get_db
app.dependency_overrides[decode_JWT] = override_get_current_user

def test_admin_read_all_authenticated(test_todo):
    response = Client.get("/admin/todo")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == [{"complete": True,"description": "Learn FastAPI","id":1,"owner_id":1,"priority":5,"title":"api"}]

def test_admin_delete_todo(test_todo):
    response = Client.delete("/admin/todos/1")
    assert response.status_code == 204

    db = TestingSessionLocal()
    model = db.query(Todo).filter(Todo.id==1).first() 
    assert model is None

def test_admin_delete_not_found():
    response = Client.delete("/admin/todos/999")
    assert response.status_code == 404
    assert response.json() == {"detail": "Todo not found"}
