# README

Architecture Decision Record

- Michael Nygard が 2011年に書いたブログ記事が広めた
- その後、AWSがADRの運用ガイドを公開していたりする
- 1決定 = 1レコード　で書いていくことでアーキ設計についての振り返りや更新に役立てる
- 判断とその理由のみを書く、設計書とはべつ


# 書く内容

1. Status
2. Date
3. Context: 背景・課題
4. Decision: 決定事項
5. Considered Option:　検討した選択肢・比較
6. Consequences: トレードオフ・注意点


# Status

**Proposed (検討段階) / Accepted (採用) / Rejected (却下)**

- 一人開発だと使わないステータス
- 使われ方
  1. 提案者がADRを書く
  2. PRで議論する
  3. 合意したら `Accepted` に変えてマージする、合意されなければ `Rejected` にしてマージ or PRを閉じる

- Rejectedを残す理由
  - 検討した選択肢をかく、かつ丸ごと選ばれなかった・提案が通らなかった場合
  - 後々に「adr-ooo で却下済み」と辿れる。残しておくことで、もしかしたら却下理由の状況が変わって再採用することもあるかも

**Deprecated (廃止)**

- Superseded との違いは「同じ問いに、新しい答えがあるか」-> ないならこっち
  - 「Mac miniで自宅運用する」に対して「自宅運用自体をやめた」

**Superseded (代替)**

- Deprecated との違いは「同じ問いに、新しい答えがあるか」-> あるならこっち
  - 「本番運用のDBに何を使うか」に対して「Cloud SQLに変えた」
- 新旧のADRを必ず互いにリンクさせる、辿れるようにする


# このプロジェクトでの使い方

**ルール**

1. ファイル名は `0003-DBにNeonをつかう.md` のように4桁通し番号と簡単なタイトル
2. ステータスの置き換え
  - `0003` を `0015` で置き換えたとき
  - 新しい方 `[Supersedes 0003](./0003-DBにNeonをつかう.md)`
  - 古い方 `[Superseded by 0015](./0015-DBをCloud-SQLに移す.md)` 
3. 古いADRで変えて良いのは状態行のみ
4. 書く基準は「別の選択肢も十分にあり得た判断」だけ
5. 実際の金額、口座の情報、個人名を書かない。例の数字は架空のものにする
6. テンプレートをコピーして使う > [template](./0000-template.md)

**Statusについて**

- Proposed と Rejected は使わない
- Accepted / Superseded / Deprecated の3つで運用する
  - Considered Option の中に Rejected を含める