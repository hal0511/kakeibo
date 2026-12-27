# 0005-アプリのDBにNeonを利用する

- Status: Accepted
- Date: 2026-12-24

# Context

- アプリに使用するDBを選択する
- [adr-0004](./0004-出先からの利用はGCPで実現する.md) での決定を踏まえてGCP系を主に比較していく
  - または外部DBとの連携の勉強を行う

# Decision

- Neonを利用する


# Considered Option

- BigQuery
  - 分析のためのDBであり、1行ずつ書き込んだり書き換えたりするアプリのDBには向かない
  - 溜まったデータを分析用に流すフェーズになったら、DWHとして利用する
- Bigtable
  - 規模が合わない
- Firestore
  - 最小構成ならほぼ無料
  - ネイティブモードで非構造化データにも対応できる
  - Stream Firestore to Bigquery で Bigquery への提供も行いやすい
  - しかし、NoSQLであるため簡単な集計のみ対応
  - 要件性質として
    - 複数テーブルを保有するRDBの構成を想定していること
    - CHECK制約や外部キーで不正な値を弾き、確定や月締めをトランザクションで扱いたい
    - そのためローカル側はPostgreSQLを利用
- GCP を使うので Cloud SQL
  - RDBであり、GCP 構成であるなら王道
  - 最小構成でも月2000円程度がかかる(固定費)
    - 最小構成 (asia-northeast1; tokyo; 2026-12-25)
      - 共有コア: `db-f1-micro` (1 vCPU, メモリ0.6GB) -> $0.014 / hour
      - SSD最小ストレージ: 10GB -> 0.00030274 / GiB hour
      - 常時起動 (730 hour) -> $10.22 + $2.21 = $12.43 (¥2,012)
      - 参照: [CloudSQLの料金 | GCP](https://cloud.google.com/sql/pricing?hl=ja)
- Neon
  - PostgreSQL
  - Freeプランで月0ドル、100CU時間のコンピュートと1GBのストレージがつく
    - 参照: [Neon Pricing](https://neon.com/pricing) (2026-12-25時点)
  - GCPの外にあるが、外部DBとの連携の勉強になる


# Consequences

- Neonは外部DBであるため、本来であれば積極的に採択するものではないが学習目的であるため受容
  - 外部DBの場合、DBとサーバーはインターネット越しの接続になるため、tokenなどをsecretManagerで管理する必要がある
    - より安全にGCPで利用するなら GCP側はVPC経由+Cloud NAT, Neon側もIP固定をする必要がある (NeonはScaleプラン)
    - AWSを使うのであればパブリックを介さずにプライベートネットワークを使える (AWS PrivateLink)
  - 請求や権限管理がGCPとNeonの2箇所で発生することになる
  - もしサービスとしてローンチ前提であるなら Firestore か Cloud SQL を利用する
- Neon無料枠は、上限に達しても超過課金はされない
  - 容量を空けるかアップグレードするまで書き込みが失敗する仕組みなので、想定外の請求は起きない
- Neonはしばらく使わないと止まるため、止まった後の最初のリクエストは起き上がるのを待つため遅くなる

