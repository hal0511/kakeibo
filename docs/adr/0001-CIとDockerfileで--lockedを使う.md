# 0001-CIとDockerfileで--lockedを使う

- Status: Accepted
- Date: 2026-12-22

# Context

- pyproject.toml と uv.lock が食い違った場合の挙動をどうするかの選択
- dev, home, CI の3箇所で依存関係をいれるとき
  - pyproject.toml を変えたのに uv.lock のコミットを忘れると場所によってバージョンがずれる場合がある
  - すると、手元では動くのに他で落ちることや、その逆が起きてしまう


# Decision

- `--locked` を採用する

`pyproject.toml` は人の意思であり、`uv.lock` は実態であることから  
食い違いが発生した場合はエラーで止まってくれた方が安全と考える


# Considered Option

- 何も付けない
    - この場合、pyproject.toml と uv.lock に食い違いが発生していた場合に勝手にuv.lockを書き換える
    - コミットされたlockファイルと異なる環境を構築する危険性がある
    - 依存関係の不整合をエラーとして検出できない

- `--frozen`
    - frozen の場合には uv.lock を一切書き換えずに書かれている通りにライブラリのバージョンを入れる
    - そもそも食い違いのチェックをしないため、uv.lockのコミット忘れに気づかない
    - 古いロックのままだと、追加したはずのパッケージが入らずに動かしてしまう

- dockerファイルは frozen, CIは locked で実装するパターン
  - 本番環境の一つ(home) では、CIを通さずに手元から直接 `make home-up` することがある
  - そのため、dockerfileでも見張っておく必要がある


# Consequences

- uv.lock を更新し忘れると, CIもビルドも止まる場合がある
- pyproject.toml を変えたら uv.lock も更新して、一緒にコミットする必要がある不便は受容する
- B3やB4で「ビルドは必ずCIを通った後に行う」形になったら、Dockerfileは --frozen にしてもよい