DEV  = docker compose -f compose.yaml -f compose.dev.yaml
HOME_ENV = docker compose -f compose.yaml -f compose.home.yaml
BK_DIR = ~/backups/kakeibo

.PHONY: help dev down test lint fmt migrate revision home-up home-down home-logs home-backup home-restore

help:
	@echo "Usage:"
	@echo "    dev           -- 開発用コンテナのイメージ作成と立ち上げ"
	@echo "    down          -- 開発用コンテナの終了"
	@echo "    test          -- pytestの実行"
	@echo "    lint          -- ruffを使ったコーディングルールの確認"
	@echo "    fmt           -- ruffを使ったコーディングルールの適応"
	@echo "    migrate       -- マイグレーションを適応"
	@echo "    revision      -- モデル変更からマイグレーションを生成"
	@echo "    home-up       -- 自宅の本番環境でのイメージ作成とコンテナ立ち上げ"
	@echo "    home-down     -- 自宅の本番環境のコンテナ終了"
	@echo "    home-logs     -- 自宅の本番環境でapiのログを流し続けて表示"
	@echo "    home-backup   -- pg_dumpを使ってバックアップファイルを $(BK_DIR) に作成"
	@echo "    home-restore  -- psqlを使って復元する. $(BK_DIR) f=でのバックアップファイルを指定 "

# こっちはgrep使って自動で ## で始まるコメント拾っってきてくれる方
# こっち使うなら説明の付け忘れ確認にもなる
# help:
# 	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?##"}; {printf "%-14s %s\n", $$1, $$2}'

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
	mkdir -p $(BK_DIR) && \
	$(HOME_ENV) exec -T db pg_dump -c --if-exists -U kakeibo kakeibo \
	> $(BK_DIR)/backup-$$(date +%Y%m%d-%H%M%S).sql

## f= でファイル名をわたす、ディレクトリはBK_DIR使うのでいらない > make home-restore f=backup-20261212-121212.sql
home-restore:
	@test -n "$(f)" || (echo "f=<ファイル名> を指定してください" && exit 1)
	$(HOME_ENV) exec -T db psql -v ON_ERROR_STOP=1 -U kakeibo kakeibo \
	< $(BK_DIR)/$(f)
