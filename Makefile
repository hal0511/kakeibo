DEV  = docker compose -f compose.yaml -f compose.dev.yaml
HOME_ENV = docker compose -f compose.yaml -f compose.home.yaml

.PHONY: dev down test lint fmt migrate revision home-up home-down home-logs home-backup

## 開発 (MacBook Air)
dev:            ## 開発環境を起動 (http://localhost:8000)
	$(DEV) up --build

down:
	$(DEV) down

test:
	$(DEV) run --rm api pytest

lint:
	$(DEV) run --rm api sh -c "ruff check . && ruff format --check ."

fmt:
	$(DEV) run --rm api sh -c "ruff check --fix . && ruff format ."

migrate:        ## マイグレーションを適用
	$(DEV) run --rm api alembic upgrade head

revision:       ## モデル変更からマイグレーションを生成: make revision m="add foo"
	$(DEV) run --rm api alembic revision --autogenerate -m "$(m)"

## 自宅運用 (Mac mini)
home-up:
	$(HOME_ENV) up -d --build

home-down:
	$(HOME_ENV) down

home-logs:
	$(HOME_ENV) logs -f api

home-backup:    ## DBをダンプ (backup-YYYYMMDD.sql)
	$(HOME_ENV) exec -T db pg_dump -U kakeibo kakeibo > backup-$$(date +%Y%m%d).sql
