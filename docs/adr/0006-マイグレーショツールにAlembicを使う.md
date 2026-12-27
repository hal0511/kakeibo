# 0006-マイグレーションにAlembicを使う

- Status: Accepted
- Date: 2026-12-25

# Context

- ORM (SQLAlchemy) と一緒につかうマイグレーションツールを選定する


# Decision

- Alembicを使用する


# Considered Option

- マイグレーションツールを使わない
  - これだと、既にデータが入ったテーブルの列を足したり変えたりはできない
  - 今後、アプリを実際に使って機能拡張していくにあたっては不適切

- dbtで管理する
  - eltのためのツール
  - dbtはテーブルを毎回作り直す前提の道具で、データを残したまま形を変える仕組みがない
  - そのため、一次データを管理することはできない

- Alembic
    - SQLAlchemyの作者が作ったので, SQLAlchemy使うなら第一候補
    - sqlalchemyで定義したschemaから自動でMigration scriptを作成
    - 履歴管理ができる
    - 定番ツール
    - FastAPIはDjangoと違ってマイグレーションの仕組みを持たないので、自分で選ぶ必要がある

- dbmate
  - 他言語サービスとDB共有する場合
  - SQLベースで統一可能
  - 私自身、SQLに慣れているため選択肢としてはありだが、SQLAlchemyを使うことから、以下の点を考慮し今回は不採用
    - SQLAlchemyのモデルから差分を自動で作れる
    - AlembicとSQLAlchemyが同じ作者なので組み合わせが素直

- Jetbase
  - 2026にリリースされている新しいツール
  - まだ情報が少ないため、勉強に利用するのは不適と判断
  - PostgreSQL、SQLite、MySQL、Snowflake、Databricks、ClickHouseが利用可能
  - 自動生成はないため、SQLを全部手書き

- simple-db-migrate
  - 言語非依存のマイグレーションツール
  - ただし、2020-09がPyPIでの最終リリース

- yoyo-migration
  - PostgreSQLも使える
  - ただし2026-12現在ではPyPIのlatest releaseが2024-08である
  - SQLAlchemyのモデルから差分を自動で作れないこともあり、今回は採用を見送る


# Consequences

- `--autogenerate` は便利だけど抜けもあるので、生成されたファイルは下書きとして扱う
  - 列名やテーブル名の変更は「削除して追加」と判定され、データがきえる
  - CHECK制約の中身の変更は検出されない、手でかく
  - NOT NULLの列を既存のテーブルに足す時既存の行に入れる値がないと失敗する
  - データの書き換えはスキーマ変更ではないので自動では出てこない
