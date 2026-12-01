FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8000

WORKDIR /app

# 開発用の依存も入れている (テストとlintを同じイメージで実行するため)。
# クラウドへ出す段階で本番用とステージを分ける。
COPY requirements.txt requirements-dev.txt ./
RUN pip install --no-cache-dir -r requirements-dev.txt

COPY . .

# 起動時にマイグレーションを適用する。Cloud Runへ出す段階でデプロイ手順側へ移す。
CMD ["sh", "-c", "alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port ${PORT}"]
