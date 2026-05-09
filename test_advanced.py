import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_endpoints():
    print("Testing /api/areas...")
    resp = client.get("/api/areas")
    assert resp.status_code == 200
    print("OK")

    print("Testing /api/trees...")
    resp = client.get("/api/trees")
    assert resp.status_code == 200
    print("OK")

    print("Testing /api/areas/filter...")
    resp = client.get("/api/areas/filter?min_usia=5")
    assert resp.status_code == 200
    print("OK")

    print("Testing /api/trees/filter...")
    resp = client.get("/api/trees/filter?status=SAKIT")
    assert resp.status_code == 200
    print("OK")
    print("All tests passed!")

if __name__ == "__main__":
    test_endpoints()
