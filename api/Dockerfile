FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8000

# コンテナの中の /app で行うよ
WORKDIR /app

# 開発用の依存も入れている (テストとlintを同じイメージで実行するため)。
# クラウドへ出す段階で本番用とステージを分ける。そのときは --no-devつけたの用意する
COPY --from=ghcr.io/astral-sh/uv:0.9 /uv /bin/uv
COPY pyproject.toml uv.lock ./ 

# uv で作られる　venvの場所を指定する
ENV UV_PROJECT_ENVIRONMENT=/opt/venv
RUN uv sync --locked

ENV PATH=/opt/venv/bin:$PATH

# Dockerfileのビルド基準(build: ./api) が api/　だから (compose.yaml の api: build: ./api で書いている)
# 前段の COPY は　ローカルでは api/pyproject.toml, api/uv.lock だったのがそのまま書いてある
COPY app ./app
COPY alembic ./alembic
COPY alembic.ini ./

# 起動時にマイグレーションを適用する。Cloud Runへ出す段階でデプロイ手順側へ移す。
CMD ["sh", "-c", "alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port ${PORT}"]
