# API入門
 
最終更新: 2026-11-19
関連パート: P3(APIの基本)、P4以降のすべてのAPI、F(フロント)
 
この資料の例は、家計簿とは関係のない「TODOリスト」で書いている。家計簿のAPIはP3以降で自分で設計するため。
 
## 1. APIとは
 
API(Application Programming Interface)は、プログラム同士がやり取りするための「窓口」とその「決まりごと」のこと。
 
レストランにたとえると分かりやすい。
 
| レストラン | ソフトウェア |
|---|---|
| メニュー | API仕様(何を頼めるか、どう頼むか) |
| ウエイター | API(窓口)。注文を受け取り、内容を確かめ、厨房に伝え、料理を運ぶ |
| 注文 | リクエスト |
| 出てくる料理 | レスポンス |
| 厨房 | 業務ロジック(計算やルール)。客からは見えない |
| 食材庫 | DB |
 
客は厨房の中を知らなくても、メニュー通りにウエイターへ注文すれば料理が出てくる。APIも同じで、使う側はサーバーの中のコードやDBを知らなくても、決まりごと通りにリクエストを送れば結果が返ってくる。
 
### 「API」という言葉の2つの使われ方
 
- **厳密な意味**: 窓口と決まりごとだけ。レストランでいえばウエイターとメニュー
- **会話での意味**: 窓口を提供するサーバーのプログラム全体。「APIを作る」「APIが落ちた」「APIサーバー」と言うときはこちらで、バックエンドとほぼ同じ意味になる
どちらの使い方も一般的。今回FastAPIで作るアプリも、ウエイター(窓口)と厨房(業務ロジック)の両方を含む1つのプログラムになる。
 
### コードとの対応
 
| レストラン | 雛形の場所 | 役割 |
|---|---|---|
| ウエイター | `app/routers/` | リクエストを受け取り、入力を確かめ、厨房を呼び、結果を返す |
| 厨房 | `app/domain/`(P2で作る) | 収支計算などの業務ルール |
| 食材庫 | DB、`app/models.py` | データの保存 |
 
設計の大事な原則は、**ウエイターに料理をさせない**こと。ルーターには計算やルールを書かず、厨房の関数を呼ぶだけにする。
 
- 厨房だけを取り出してテストできる(P2でDBもWebも使わずにテストするのはこのため)
- 窓口が増えても同じ厨房を使える(画面、Gmail転送の取り込み、定期実行の処理など)
- 窓口の仕組み(FastAPI)を変えても、業務ルールは書き直さずに済む
### 「リクエストを送る道具」との違い
 
curlやPostmanのような、リクエストを送る道具は「客」の側。今回作るのは、リクエストを受け取って処理し、レスポンスを返すサーバーの側(ウエイターから食材庫まで)。
 
この家計簿では、フロント(ブラウザの画面)が客になる。画面とサーバーを分けておくと、画面を作り直してもサーバーはそのまま使えるし、将来スマホアプリやGmail転送の取り込み(X1)からも同じAPIを使える。
 
### データエンジニアの知識との対応
 
- **API仕様**はデータコントラクトに近い。「この形のデータをやり取りする」という約束で、勝手に変えると相手が壊れる
- **後方互換**はスキーマ進化と同じ考え方。項目を足すのは安全、消したり型を変えたりすると壊れる
- **冪等性**も同じ意味で使う。同じリクエストを何回送っても結果が同じになる性質
## 2. HTTPの基本
 
Web APIは、HTTPという通信の決まりごとの上で動く。ブラウザがWebページを開くのと同じ仕組み。
 
### リクエスト
 
```
POST /api/todos?notify=true HTTP/1.1      ← メソッド、パス、クエリ
Host: localhost:8000
Content-Type: application/json            ← ヘッダー(付帯情報)
 
{"title": "牛乳を買う", "due": "2026-11-20"}  ← ボディ(送るデータ)
```
 
| 部品 | 役割 | 例 |
|---|---|---|
| メソッド | 何をしたいか | `GET`、`POST` |
| パス | 何に対してか | `/api/todos/12` |
| クエリ | 絞り込みや並び順などの追加条件 | `?done=false&sort=due` |
| ヘッダー | 付帯情報(データの形式、ログイン情報など) | `Content-Type: application/json` |
| ボディ | 送るデータ本体。`POST`や`PATCH`で使う | JSON |
 
### レスポンス
 
```
HTTP/1.1 201 Created                      ← ステータスコード
Content-Type: application/json
 
{"id": 12, "title": "牛乳を買う", "due": "2026-11-20", "done": false}
```
 
データの形式は、ほぼJSONが使われる。
 
## 3. メソッド
 
| メソッド | 意味 | 安全(データを変えない) | 冪等 |
|---|---|---|---|
| `GET` | 取得する | はい | はい |
| `POST` | 新しく作る、または操作を実行する | いいえ | いいえ |
| `PUT` | 丸ごと置き換える | いいえ | はい |
| `PATCH` | 一部だけ変える | いいえ | 実装による |
| `DELETE` | 消す | いいえ | はい |
 
`POST`だけが冪等でない。同じ`POST`を2回送ると、TODOが2件できてしまう。通信が切れて再送する場面で問題になるので、二重登録を防ぐ仕組み(リクエストに一意なキーをつける、など)が必要になることがある。
 
`PUT`は送らなかった項目が消える(丸ごと置き換え)ので、画面から一部を直す用途では`PATCH`を使うことが多い。
 
## 4. ステータスコード
 
結果を3桁の数字で返す。先頭の数字で大まかな意味が決まる。
 
| コード | 意味 | 使う場面 |
|---|---|---|
| `200 OK` | 成功 | 取得や更新の成功 |
| `201 Created` | 作成した | `POST`で新しく作れた |
| `204 No Content` | 成功、返すものはない | 削除の成功 |
| `400 Bad Request` | リクエストがおかしい | 業務ルール違反など |
| `401 Unauthorized` | ログインしていない | P7で使う |
| `403 Forbidden` | ログインしているが権限がない | P7で使う |
| `404 Not Found` | 対象がない | 存在しないIDを指定した |
| `409 Conflict` | 今の状態と衝突する | 名前の重複、締めた月の変更など |
| `422 Unprocessable Content` | 入力の形が正しくない | 必須項目の欠け、型の違い(FastAPIが自動で返す) |
| `500 Internal Server Error` | サーバー側の不具合 | バグ。意図して返すものではない |
 
2xxは成功、4xxは「リクエストした側の問題」、5xxは「サーバー側の問題」。4xxと5xxを正しく分けると、画面側はエラーの出し方を決めやすくなる。
 
## 5. REST的な設計
 
Web APIの設計で最も一般的なのが、REST(レスト)と呼ばれる考え方。厳密な規格ではなく、慣習の集まりとして理解しておけばよい。
 
### 基本: 名詞のURLと動詞のメソッド
 
URLには「もの(リソース)」を名詞で書き、何をするかはメソッドで表す。
 
| やりたいこと | REST的 | 避けたい例 |
|---|---|---|
| TODOの一覧 | `GET /todos` | `GET /getTodos` |
| TODOを作る | `POST /todos` | `POST /createTodo` |
| 1件取得 | `GET /todos/12` | `GET /todo?id=12` |
| 一部を更新 | `PATCH /todos/12` | `POST /updateTodo` |
| 削除 | `DELETE /todos/12` | `GET /deleteTodo/12` |
 
- 一覧(コレクション)は複数形: `/todos`
- 1件(アイテム)はIDつき: `/todos/12`
- 親子関係は入れ子にする: `/todos/12/comments`(TODO 12についたコメント)。深くしすぎない(2段まで)
### 一覧の絞り込みとページ分け
 
クエリで表す。
 
```
GET /todos?done=false&due_before=2026-12-01&sort=due&limit=20&offset=40
```
 
件数が増えるものは、最初からページ分け(`limit`と`offset`、またはカーソル)を考えておく。
 
### CRUDに収まらない操作
 
「完了にする」のような状態の変化は、2つの書き方がある。
 
| 書き方 | 例 | 向いている場面 |
|---|---|---|
| 項目の更新として | `PATCH /todos/12` に `{"done": true}` | 単純に値が変わるだけ |
| 操作として | `POST /todos/12/complete` | 状態が変わるときに検証や副作用がある(他のデータも変わる、戻せない、など) |
 
どちらも正解になりうる。迷ったら、「その操作に業務上の意味やルールがあるか」で決める。ルールがあるなら操作として独立させたほうが、検証を1か所にまとめやすい。
 
## 6. APIの設計の進め方
 
1. **使う場面から出発する**: 画面でユーザーが何をするかを並べる(P0のシナリオ)
2. **リソースを決める**: 名詞を拾う。DBのテーブルと1対1である必要はない
3. **エンドポイントの一覧を作る**: メソッド、パス、目的を表にする
4. **入出力の形を決める**: リクエストのボディ、レスポンスの項目、必須か任意か
5. **エラーを決める**: 何が起きたら、どのステータスコードで、どんなメッセージを返すか
6. **コードに落とし、テストを書く**
### 設計の原則
 
- **APIの形はDBの形と分ける**: テーブルをそのまま返さない。DBの都合(内部の列、結合の構造)が画面に漏れると、DBを変えるたびに画面が壊れる。FastAPIでは、入力用と出力用のPydanticモデルをDBのモデルとは別に作ることで分ける
- **ウエイターに料理をさせない**: 業務ルールはルーターではなく厨房(`app/domain/`)に書く(1. APIとは、を参照)
- **名前と形を揃える**: 日付の書き方、IDの名前、一覧の返し方を全エンドポイントで統一する
- **入力は疑う**: 画面からの値でも検証する。画面を通さずにAPIを直接叩くこともできるため
- **計算はサーバーでやる**: 収支のような業務ロジックは画面側に持たせない。画面が複数になっても結果が同じになる
- **変更は後方互換に**: 項目を足すのは安全。消す、名前を変える、型を変えるときは、利用側を先に直す
## 7. OpenAPI仕様
 
OpenAPIは、APIの仕様(メニュー)を機械が読める形で書くための標準の書式。YAMLかJSONで書く。以前はSwaggerと呼ばれていた。
 
### 何が書かれているか
 
```yaml
openapi: 3.1.0
info:
  title: TODO API
  version: 0.1.0
paths:
  /todos:
    post:
      summary: TODOを作る
      requestBody:
        content:
          application/json:
            schema:
              $ref: "#/components/schemas/TodoIn"
      responses:
        "201":
          description: 作成した
          content:
            application/json:
              schema:
                $ref: "#/components/schemas/TodoOut"
        "422":
          description: 入力の形が正しくない
components:
  schemas:
    TodoIn:
      type: object
      required: [title]
      properties:
        title: { type: string, maxLength: 100 }
        due: { type: string, format: date }
    TodoOut:
      allOf:
        - $ref: "#/components/schemas/TodoIn"
        - type: object
          properties:
            id: { type: integer }
            done: { type: boolean }
```
 
パスとメソッドごとに、受け取るもの、返すもの、起こりうるエラーが書かれている。
 
### 何に使えるか
 
- **ドキュメント**: 仕様から操作できる画面(Swagger UI)が作れる。FastAPIの `/docs` がこれ
- **フロントとの契約**: フロントを書く側(今回はClaude)は、この仕様だけを見て画面を作れる。要件定義の「分業」の節で、レーンAとレーンDの契約をOpenAPIにしているのはこのため
- **コードの自動生成**: 仕様から、呼び出す側のコード(型つきのクライアント)を自動で作れる
- **テスト**: 実装が仕様通りに動いているかを検証できる
### 仕様が先か、コードが先か
 
| 方式 | やり方 | 向いている場面 |
|---|---|---|
| コードファースト | コードを書き、仕様を自動生成する | 作る人と使う人が近い。今回はこちら |
| スペックファースト | 先にOpenAPIのYAMLを書いて合意し、それから実装する | チームが分かれている、外部に公開する |
 
今回はFastAPIがコードから仕様を自動生成するので、コードファースト。生成された仕様は `/openapi.json` で見られる。
 
## 8. FastAPIでの対応関係
 
FastAPIでは、Pythonの書き方がそのままHTTPとOpenAPIに対応する。
 
```python
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field
 
router = APIRouter(prefix="/todos", tags=["todos"])
 
 
class TodoIn(BaseModel):                     # リクエストのボディの形
    title: str = Field(max_length=100)
    due: date | None = None
 
 
class TodoOut(TodoIn):                       # レスポンスの形
    id: int
    done: bool
 
 
@router.post("", response_model=TodoOut,     # メソッドとパス、返す形
             status_code=status.HTTP_201_CREATED)
def create_todo(body: TodoIn) -> TodoOut:    # 引数の型でボディを受け取る
    ...
 
 
@router.get("/{todo_id}", response_model=TodoOut)
def get_todo(todo_id: int) -> TodoOut:       # パスの {todo_id} が引数に入る
    todo = ...
    if todo is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "TODOがありません")
    return todo
 
 
@router.get("", response_model=list[TodoOut])
def list_todos(done: bool | None = None) -> list[TodoOut]:   # クエリは普通の引数
    ...
```
 
| Pythonの書き方 | HTTPでの意味 |
|---|---|
| `@router.post("/...")` | メソッドとパス |
| パスに含まれる引数(`todo_id`) | パスパラメーター |
| 単純な型の引数(`done: bool`) | クエリ |
| Pydanticモデルの引数(`body: TodoIn`) | リクエストのボディ |
| `response_model=` | レスポンスの形 |
| `status_code=` | 成功時のステータスコード |
| `raise HTTPException(...)` | エラーのレスポンス |
 
型を書くだけで、入力の検証(違えば422を自動で返す)、仕様の生成、`/docs` の画面が手に入る。
 
## 9. 試し方
 
- **`/docs`**: ブラウザで開くと、全エンドポイントの一覧が出る。「Try it out」からその場でリクエストを送れる
- **curl**: ターミナルから送る
```sh
curl http://localhost:8000/api/todos
curl -X POST http://localhost:8000/api/todos \
  -H "Content-Type: application/json" \
  -d '{"title": "牛乳を買う"}'
```
 
- **テスト**: FastAPIの `TestClient` で、サーバーを立てずにリクエストを送れる。雛形の `api/tests/` がこの形
## 10. 今後出てくる話題
 
- **認証**: 誰がリクエストしたかを確かめる仕組み。ヘッダーにログイン情報を載せる(P7)
- **CORS**: 画面とAPIが別のドメインにあるときに必要になるブラウザの制限。今回は同じコンテナから配信するので基本的に不要
- **バージョニング**: 互換性のない変更をするときに `/api/v2/...` のように分ける方法。2人用のアプリでは、画面とAPIを同時に更新できるので通常は不要
 