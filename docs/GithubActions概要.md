# Github Actions 概要

- GitHubAcitonsはリポジトリで何かが起きたら決めた処理を自動で実行する仕組み
  - PRを出したらテストを回す (CI)
  - mainにマージしたらデプロイする (CD)
- 処理はGitHubが用意したサーバーで実行される


## CI / CD

**CI (継続的インテグレーション)**

変更のたびに, lint / テスト / ビルドを自動で回し、壊れていないことを確認する

**CD (継続的デリバレーション)**

CIで行った変更を自動で環境に反映する

## 用語

- ジョブ
  - ワークフローの中の処理のまとまり
  - ジョブごとに別のマシンで動く
  - デフォだと並列実行
- ステップ
  - ジョブの中の１つの手順
- ランナー
  - ジョブを実行するマシン
- アクション
  - 他のひとが作った再利用できるステップ
  - `uses:` で呼ぶ
- サービスコンテナ
  - ジョブの間だけ横で動かすコンテナ
  - テスト用のPostgreSQLとか
- シークレット
  - パスワードやキーを安全に渡す仕組み
  - ログには伏字で出てくる

## ファイルの置き場

- `.github/workflows/` の中のyamlファイルがそれぞれ1つのワークフローになる
- ファイル名は自由
- pushするだけで有効になり、別の設定画面はいらない

## 今回のciファイル

```yaml
# ci.yaml

name: ci

# いつ動かすか
on:
    pull_request:
    push:
        branches: [main]

# ジョブの定義
jobs:
    # job名、1つめ
    api:
        runs-on: ubuntu-latest  # ランナーのマシンを指定
        defaults:
            run:
                working-directory: api  # run: の手順は api/ の中で実行
        # docker-composeのserviceと同じ扱い
        services:
            postgres:
                image: postgres:17
                env:
                    POSTGRES_USER: kakeibo
                    POSTGRES_PASSWORD: kakeibo
                    POSTGRES_DB: kakeibo
                ports:
                    - 5432:5432  # ランナーの localhost:5432 でつながる
                options: >-  # DBが起動しきるまで待つための設定
                    --health-cmd "pg_isready -U kakeibo -d kakeibo"
                    --health-interval 5s
                    --health-timemout 3s
                    --health-retries 10
        env:
            DATABASE_URL: postgresql+psycopg://kakeibo:kakeibo@localhost:5432/kakeibo
        steps:
            - uses: actions/checkout@v4  # リポジトリのコードを取ってくる
            - uses: actions/setup-python@v5  # pythonを入れる
                with:
                    python-version: "3.12"
            - uses: astral-sh/setup-uv@v6
                with:
                    enable-cache: true
            - run: uv sync --frozen
            - name: Lint
                run: ruff check . && ruff format --check .
            - name: マイグレーションを適応できるか
                run: alebic upgrade head
            - name: モデルとマイグレーションが一致しているか
                run: alembic check
            - name: Test
                run: pytest

    # 2つ目のジョブ
    image:
        runs-on: ubunts-latest
        steps:
            - uses: actions/checkout@v4
            - name: Dockerイメージをビルドできるか
                run: docker build ./api
```


## 結果の見方

- PRの画面: 下の方のチェック欄にジョブごとに成功（緑）・失敗（赤）・実行中（黄色）がでる
- Actionsタブ: リポジトリ上部の「Actions」で全実行の一覧とログが見られる。失敗したステップを開くとエラー出力がそのまま読める
- 再実行: 実行画面の「Re-run jobs」でコードを変えずにもう一度回せる（一時的な失敗の切り分けに使う）


## ブランチ保護

- CIを回すだけでなく「通らないとマージできない」ようにするためには、GitHub側の設定が必要
- リポジトリの Setting > Rules (Rulesets) か Branches で main に対して以下を設定
  - main への直接pushを禁止し、PRを必須にする
  - マージ前に通っているべきチェックとして 2つのジョブを指定する
- 一人開発でも入れておこう。


# よくあるつまずきポイント

- YAMLのインデント
  - yamlあるあるなので注意
- `working-directory` は `run:` にだけ効く
  - `uses:` のアクションには効かないので、パスはリポジトリの先頭から書く
- サービスコンテナへの接続先
  - ジョブがランナーの上で直接動くときは `localhost`
  - ジョブ自体をコンテナの中で動かす設定にしt場合はサービス名で繋ぐ
- ジョブ同士はファイル共有しない
  - 別のマシンで動くため。順番を決めたかったら `needs:` で指定
  - ファイルを渡したい場合はアーティファクトを使う
- ローカルでのテストで通るが、github actionsで落ちる時は
  - バージョン違い、環境変数の不足、DBの違い
