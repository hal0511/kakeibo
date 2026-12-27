import os

# DATABASE_URL が未設定ならSQLiteで動かす (CIとComposeではPostgresを指す)。
# app を import する前に設定する必要がある。
os.environ.setdefault("DATABASE_URL", "sqlite:///./test.db")

import pytest
from fastapi.testclient import TestClient

from app.db import engine
from app.main import app
from app.models import Base


@pytest.fixture(autouse=True)
def _clean_db():
    """テストごとに全テーブルを作り直す。"""
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    yield


@pytest.fixture 
def client() -> TestClient:
    return TestClient(app)
