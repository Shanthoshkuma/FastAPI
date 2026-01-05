from fastapi.testclient import TestClient
from ..main import app
from fastapi import status 

#create root package for test file to access main app

client = TestClient(app) 


def test_return_health_check():
    response = client.get("/healthy")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {"status" : "OK"}