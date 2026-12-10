# test_api.py

## テストの関数でclientを引数でわたしているが、どこからきているか

- conftest.py の fixture
    1. pytest起動
    2. conftest.py という名前のファイルを自動的に読み込む
    3. test_で始まる関数を探す
    4. 引数 client を見て、同じ名前のfixtureを探し、その戻り値を渡す
    5. auto_use=True がついた _clean_dbは引数に書かなくても毎回動く

## pytest実行で自作モジュールが見つからない

- pythonがimportする時に探すのは　sys.path
  - pyproject.toml にpytest時にどこから探してもらうか書いておかないと見つからないと言われてしまう
  ```python
  [tool.pytest.ini_options]
  pythonpath = ["."]
  testpaths = ["tests"]
  ```