# Alembic概要

**何をする道具**

- DBのスキーマの変更管理するマイグレーションツール
- 列をたす、制約をかえるといった変更を番号付きファイルとして積み重ねる
- DBスキーマ変更専用のgitのようなもの

SQLAlchemy とセットでつかう

**SQLAlchemy**

- テーブルをPythonのクラスで定義し、Pythonからデータを読み書きする (ORM)

**dbtとの役割のちがい**

- dbtが扱うのは元データから計算した派生データ, 壊れても再計算できる
  - viewで作る設計なら、そもそも毎回作り直し
- アプリのDBに使うのは一次データであり、どこからも再計算できない
  - アプリのDBでは既存のデータを残したままテーブルを書き換える必要がある　（マイグレーション）

## ファイル構成

```
+-- alembic.init
+-- alembic/
    +-- env.py
    +-- script.py.mako
    +-- versions/
```

**alembic.init**

- 設定ファイル
  - マイグレーションの置き場
  - ログ

**alembic/env.py**

- 実行の処理
- 接続先 (DATABASE_URL)
- 比較対象のモデル (Base .metadata)

**alembic/script.py.mako**

- 新しいマイグレーションファイルの雛形
- Makoというテンプレートエンジンの書式

**alembic/versions/**

- マイグレーション本体、1つの変更につき1ファイル


## 仕組み

- `versions/` の各ファイルは自分のID (version) と一つ前のID (down_revision) をもつ
- gitのコミットが親を指すのとおなじ

各ファイルには2つの関数がある

- `upgrade()`: 変更をあてる処理
- `downgrade()`: 変更を元に戻す処理

DBの中には `alembic_version` というテーブルがあり、そのDBがどこまで適応済みかを記録している.  
`slembic upgrade head` を実行すると、記録された位置から最新 (head) までのまだ当てていない変更だけを順に当てる.  


## よく使うコマンド

- `alembic revision --autogenerate -m "add memo"`
  - モデルとDBの差分から更新ファイルをつくる
- `alembic revision -m "backfill memo"`
  - 空の変更ファイルを作る（データの書き換えなど、手で書くとき）
- `alembic upgrade head`
  - 最新まで適応する
- `alembic downgrade -1`
  - 1つ戻す
- `alembic downgrade base`
  - 全て戻す（テーブルが空になる、開発環境でのみ使うこと）
- `alembic current`
  - このDBが今どこまで適応済みかを表示する
- `alembic history`
  - 変更の履歴を表示する
- `alembic check`
  - モデルとDBにズレがないか確かめる (CIで使っている)


## 列を一つ足す時の流れ

1. `model.py` のクラスに列を足す
2. 変更ファイルを作る
3. 生成されたファイルを必ず読む　（事項の落とし穴を確認）
4. migrateを適応し、`alembic downgrade -1` で戻せるかも確認する
5. モデルの変更と変更ファイルを同じコミットに入れる


## 自動生成の落とし穴

`--autogenerate` は便利だけど抜けもあるので、生成されたファイルは下書きとして扱う

- 列名やテーブル名の変更
  - 「削除して追加」と判定され、データがきえる
  - `op.alter_column(..., new_column_name=...)` にてで書き換える
- CHECK制約の中身の変更
  - 検出されない、手でかく
- NOT NULLの列を既存のテーブルに足す
  - 既存の行に入れる値がないと失敗する
  - `server_default` を指定するか、「NULL可で追加　→ 値を埋める → NOT NULLに変更」の3ステップで対応
- データの書き換え
  - スキーマ変更ではないので自動では出てこない
  - `op.execute("UPDATE ....")` でDDL


## 主な操作

変更ファイルの中は `op` を使う

```python

op.add_column("expenses", sa.Column("memo", sa.String(512), nullable=True))
op.drop_column("expenses", "memo")
op.alter_column("expense", "payee", new_column_name="store_name")
op.create_index("ix_expenses_paid_on", "expenses", ["paid_on"])

# それか、excuteで生SQLを書くでもok

op.excecute("UPDATE expense SET memo = '' WHERE memo IS NULL")

```


## 運用上の注意

- マイグレーションはアプリより先に当てる
  - 当たり前だが...新しいコードが新しい列を読む前には列が存在する必要がある
- 後方互換を保つ
  - 新しい列を足す → 新旧両方のコードが動く状態にする → 古い列を消す
  - expand / contract を守る
    - 古いコードが動いたままでも壊れないので
- 適用済みのファイルは書き換えない
  - 他の環境にもう当たっている変更を書き換えると、環境ごと構造がズレる
  - 直したい時は新しい変更ファイルを作る
- ブランチで同時に変更を作るとheadが2つになる
  - `alembic heads` で確認し、`alembic merge` でまとめる


## 同じ種類の道具
 
マイグレーションツールでスキーマを管理するのは、RDBを使うアプリの一般的な慣習。言語やフレームワークごとに定番がある。
 
言語・フレームワークとマイグレーションの定番

- Python + SQLAlchemy | Alembic
- Django | 組み込みのマイグレーション 
- Ruby on Rails | Active Record Migrations
- Node.js | Prisma Migrate など
- Java | Flyway、Liquibase
- Go | golang-migrate、goose、Atlas(次の節)
- 言語を問わない | dbmate、golang-migrate、Atlas
 
AlembicはSQLAlchemyと同じ作者が作っていて、モデルとの差分検出が一番素直に動くので今回の組み合わせではほぼ第一候補  
SQLファイルだけで管理したいなら、dbmateのような道具も選択肢になる
 

## 2つの流儀: モデル中心とSQL中心
 
マイグレーションツールは、何を「正」とするかで大きく2つに分かれる。
 
- モデル中心
  - ORMのクラス。そこからSQLの変更を自動で作る
  - Alembic、Django、Rails、Prisma
- SQL中心
  - SQLファイル。人がSQLを直接書く
  - golang-migrate、goose、dbmate、Flyway 
- 宣言型
  - 「あるべきスキーマ」の定義。今のDBとの差分を自動で計算して当てる
  - Atlas(Terraformに近い考え方)


## Goの場合
 
Goは「暗黙の魔法を嫌い、何が起きているかを明示する」文化が強く、重いORMがあまり好まれない。  
そのためSQL中心の流儀が主流で、スキーマもクエリもSQLで書き、sqlcのような道具でSQLからGoのコードを自動生成する組み合わせがよく使われる。
 
- golang-migrate
  - SQLファイル(適用用と巻き戻し用の2つ) 
  - 最も広く使われている。CLIとして単体でも使え、Go以外のプロジェクトでも使われる
- goose
  - SQLファイル、またはGoのコード
  - 1ファイルに適用と巻き戻しを書ける。複雑なデータ移行はGoで書ける
- Atlas
  - 宣言型
  - 比較的新しく、Go以外の言語でも使える
- GORMのAutoMigrate
  - ORMのモデルから自動でテーブルを作る
  - 手軽だが、列の削除や変更を管理しない。本番では上のツールと組み合わせることが多い
 
SQLに慣れている人にとっては、SQL中心の流儀のほうが何が起きているか分かりやすい。  
今回はPythonで作るのでAlembicを使うが、Alembicでも `op.execute()` で生のSQLを書けるので、SQL寄りの書き方を試すこともできる。
 