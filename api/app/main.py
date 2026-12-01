from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.routers import categories, health

app = FastAPI(title="家計簿アプリ", version="0.1.0")

# APIはすべて /api 配下。OpenAPI仕様 (/docs, /openapi.json) がフロントとの契約になる。
app.include_router(health.router, prefix="/api")
app.include_router(categories.router, prefix="/api")

# フロントの静的ファイル。APIより後にマウントする (先だと /api を奪う)。
static_dir = Path(__file__).parent / "static"
app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")
