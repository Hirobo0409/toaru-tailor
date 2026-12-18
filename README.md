# とあるテーラーの独り言

メンズの服・靴・手入れ用品の選び方を、テーラーの目線で書く記事サイトです。

公開先: https://hirobo0409.github.io/toaru-tailor/

## しくみ

- `articles/` に記事を1本1ファイルで置く。前置きの `date` の日の朝6時（日本時間）に公開される（予約公開）。
- 毎朝6時に GitHub Actions が動き、楽天の商品を取り直し、サイトを組み立て、公開前チェックを通ったときだけ公開する。
- チェックの中身: 【PR】表記と開示文があるか、言い過ぎの表現（`rules/ng_words.txt`）がないか、本文が1,500文字以上か、リンクが生きているか。
- 書き方の決まりは `rules/writing-guide.md`、これから書くテーマの一覧は `topics.csv`。

## 楽天のキー

GitHub の Settings → Secrets and variables → Actions に、次の3つを入れる（コードには書かない）。

- `RAKUTEN_APPLICATION_ID`
- `RAKUTEN_ACCESS_KEY`
- `RAKUTEN_AFFILIATE_ID`

入っていないあいだは、比較表の場所に「準備中」と出る。

## 手元で確かめる

```
pip install markdown==3.7
python scripts/build.py
python scripts/check.py
```
