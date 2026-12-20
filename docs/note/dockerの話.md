# dockerの話

## コマンド

- `docker compose -f`: -f はファイル参照、つなげてかける
  - `docker compose -f compose.yaml -f compose-dev.yaml` は順番に読んでいく
  - そしてサービスの中の記述を合体させてくれるので、基本要素と追加要素で環境分けとかできる
  - ただし、サービスの中の項目の種類によって合体方法がかわる
    - `command`　のような1つのあたいは上書き
    - `environment`　みたいな　名前:値　の集まりは名前ごとに合わさり、同じ名前なら上書き
    - `ports` みたいなリストは足される

- `exec` はすでに動いているコンテナの中で、コマンドを実行する
- `-T` は出力をファイルに流す時に付ける。つけないと改行コードなどが混ざって壊れる場合も(端末を割り当てない=画面操作をしない)
  - これをつけないと「人が読むように」改行コードとか付けるので、ファイルの中身そのままでは無くなってしまいエラーの元になる
  - ファイルのやり取りは `-T` をつけて実行する
- `docker compose -f compose.yaml exec -T db db_dump` なら
  - compose.yaml の中で db のサービスにて　db_dump を実行する
  - このあとに `-U user` を書いて、誰で中に入るか。指定し、その後ろの引数をわたす
    - `exec db db_dump -U user db_name` で　db_name を書き出すこと


**makefileの中身**

- `$(HOME) exec -T db pg_dump -U kakeibo kakeibo > backup-$$(date +%Y%m%d).sql`
  - `>` の後ろは exec の外のため、mac mini のシェルで実行される


## サービスの中の項目

- `restart` 再起動の要件
  - `unless-stopped` はコンテナが落ちてdockerが再起動したら自動立ち上げ
  - ずっと動いてて欲しい時は使う
- `ports`
  - 書かない場合には同じcomposeネットワーク内のコンテナ同士であれば繋がる
  - アプリコンテナからアクセスするならdb側は書かなくてもok
  - 書かないと、localhostからはつなげない

## ビルド (build: ./api) とマウント (./api:/app*) は別

- いつ
  - build: イメージを作るとき
  - マウント: コンテナを起動するとき(devだけ)
- 何をする
  - build: api/ の中身をDockerに送り、Dockerfileの COPY はそこを基準に読む
  - マウント: できたコンテナの /app を、Macの api/ で上から覆う
  
- `COPY pyproject.toml ...` と書けるのは、マウントのおかげではない
  - ビルドの基準が ./api だからです (dockerファイルの置き場所)

- `WORKDIR /app` は、コンテナの中で作業する場所を決めているだけ, 名前が同じなのはたまたまで
- homeの compose.home.yaml にはマウントがない
  - Mac miniでは、イメージだけで完結して動く必要があるので

## 匿名ボリューム

- compose で名前付きボリュームを指定せずにパスだけ書いた時に作られる適当な名前のボリューム
- 匿名ボリュームの中身がイメージからコピーされるのはボリュームがからのとき（最初の１回）だけ
- `docker compose up` は、コンテナを作り直す時、前のコンテナの匿名ボリュームを引き継ぐ
- なので、以下の場合に面倒なことになる
  - 改修途中で `uv add` して .venv に新しいパッケージが追加される
  - `compose up` で使われるのは一番最初の `.venv`　
  - すると、追加したはずのパッケージが入っておらずイメージは正しくビルドされているのに `ModuleNotFoundError` 発生