# uvのこと

- ロックファイルに書かれるのは実際に入れたversion
- `project.toml` には自分が使うパッケージ。バージョンの受け入れられる範囲
- `uv.lock` はuvが自動生成し依存パッケージまで全部書いてくれる、人間が書くのは project.toml

**始め方**

- `uv --init` で今いるディレクトリに作成される　
- 今回であれば api/ の中でok, compose.yaml は api/ の中しかイメージを送らない
  - ホームディレクトにあっても project.toml は docker から見れない
- project.toml の requires-python は dockerfile に合わせる
- `uv add` と　`uv add --dev` で追加していく
- `uv lock` でロックファイル作成

**DockerfileとCI**

- `uv sync --frozen` で環境に入れる
  - `uv sync --frozen --no-dev` なら dev の入れない (本番用のイメージを作る時はこっちになる)
- そもそも --frozen は
  - project.toml と　uv.lock が食い違っていたときの挙動を制御する
  - `--frozen`: uv.lock を一切書き替えず、書かれている通りに入れる。食い違いのチェックすらしない
  - `--locked`: 食い違っていたらエラーでとまる
- なのでどっちかは入れておくこと、私的には
  - pyproject.toml が「人の意思」で uv.lock が「実態」なら、食い違っているのは何かがおかしい
  - 黙って進めるより、止まって知らせてくれる方が安全
- とはいえ、dockerfile はチェックなしの素早さで --frozen
- CI は安全重視で --locked でやっているパターンもあるそう。こっちで止まるので2重にする必要はないって理由