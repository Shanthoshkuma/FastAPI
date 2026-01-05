from sqlalchemy import create_engine, text
from sqlalchemy.pool import StaticPool
from sqlalchemy.orm import sessionmaker
from ..database import Base 
from ..main import app
import pytest
from fastapi.testclient import TestClient
from ..models import Todo, users
from ..routers.auth import bcrypt_context


SQLALCHEMY_TEST_DATABASE_URL = "sqlite:///./test.db"


engine = create_engine(SQLALCHEMY_TEST_DATABASE_URL,connect_args={"check_same_thread": False},
                       poolclass= StaticPool)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

#override the database dependency
# when we are running a test we want to use this dependency injection so we need to override the get_db function in our main app
#app.dependency_overrides[get_db] = override_get_db

#overide user authentication dependency 
# we want to make sure that we just mock and fake the user whenever we are running tests 

def override_get_current_user():
    return {"username": "testuser", "id": 1, "role": "admin"}

#app.dependency_overrides[decode_JWT] = override_get_current_user

Client = TestClient(app)


# when we ran test , we add an item to our test database and then we retrieve it back to make sure that this api everything is working as expected
#then delete the item from the database after the test is complete to maintain test isolation
#This is going to be a database values
@pytest.fixture
def test_todo():
    todo = Todo(
        title = "api",
        description = "Learn FastAPI",
        priority = 5,
        complete = True,
        owner_id = 1 # assuming the test user has id 1
    )

    db = TestingSessionLocal()
    db.add(todo)
    db.commit()
    yield todo # provide the todo to the test
    with engine.connect() as connection:
        connection.execute(text("DELETE FROM todos;"))
        connection.commit()


@pytest.fixture
def test_user():
    user = users(
        username="codingwithshan",
        email = "codingwithshan@gmail.com",
        first_name="shan",
        last_name="thosh",
        hashed_password=bcrypt_context.hash("1234"),
        role ="admin",
        phone_number="9361963528"
    )

    db = TestingSessionLocal()
    db.add(user)
    db.commit()
    yield user
    with engine.connect() as connection:
        connection.execute(text("DELETE From users;"))
        connection.commit()


