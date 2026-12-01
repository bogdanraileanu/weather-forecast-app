from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_default_temperature_endpoint():
    response = client.get("/temperature")
    assert response.status_code == 200
    assert "message" in response.json()

def test_specific_city_temperature_endpoint():
    response = client.get("/temperature?city=Bucharest")
    assert response.status_code == 200
    assert "Bucharest" in response.json()["message"]

def test_temperature_endpoint_with_days():
    response = client.get("/temperature?city=Bucharest&days=3")
    assert response.status_code == 200
    assert "3 days" in response.json()["message"]

def test_temperature_endpoint_with_unit():
    response = client.get("/temperature?city=Bucharest&days=3&unit=F")
    assert response.status_code == 200
    assert "°F" in response.json()["message"]

def test_default_rain_endpoint():
    response = client.get("/rain")
    assert response.status_code == 200
    assert "message" in response.json()

def test_specific_city_rain_endpoint():
    response = client.get("/rain?city=Bucharest")
    assert response.status_code == 200
    assert "Bucharest" in response.json()["message"]

def test_rain_endpoint_with_days():
    response = client.get("/rain?city=Bucharest&days=3")
    assert response.status_code == 200
    assert "3 days" in response.json()["message"]

def test_invalid_city_temperature_endpoint():
    response = client.get("/temperature?city=InvalidCity")
    assert response.status_code == 404

def test_invalid_city_rain_endpoint():
    response = client.get("/rain?city=InvalidCity")
    assert response.status_code == 404

def test_invalid_endpoint():
    response = client.get("/InvalidEndpoint")
    assert response.status_code == 404

def test_temperature_for_invalid_days():
    response = client.get("/temperature?city=Bucharest&days=11")  # Assuming 5 is the max supported
    assert response.status_code == 400
    assert "must be between" in response.json()["detail"]

def test_rain_for_invalid_days():
    response = client.get("/rain?city=Bucharest&days=11")  # Assuming 5 is the max supported
    assert response.status_code == 400
    assert "must be between" in response.json()["detail"]

def test_invalid_unit_parameter():
    response = client.get("/temperature?city=Bucharest&unit=X")  # Testing Invalid unit
    assert response.status_code == 400
    assert "Invalid unit parameter" in response.json()["detail"]