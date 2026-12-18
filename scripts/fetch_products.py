"""楽天市場の商品を取ってきて _data/products/<slug>.json に書く。

使う秘密情報（GitHub の Secrets に入れる。コードやファイルには書かない）:
  RAKUTEN_APPLICATION_ID  楽天ウェブサービスのアプリID
  RAKUTEN_ACCESS_KEY      楽天ウェブサービスのアクセスキー
  RAKUTEN_AFFILIATE_ID    楽天アフィリエイトID

3つのどれかが無いときは、何もせずに終わる（サイトは「準備中」の表示で公開される）。

記事の前置き（--- で囲んだ部分）で、取ってくる商品を決める:
  rakuten_keyword:   検索する言葉（必須。無い記事は商品表を付けない）
  rakuten_min_price: 下限の価格（円）
  rakuten_max_price: 上限の価格（円）
  rakuten_hits:      表に出す数（既定 3）
"""
from __future__ import annotations

import datetime as dt
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import ROOT, PRODUCTS_DIR, load_config, parse_front_matter, today_jst  # noqa: E402

ENDPOINT = "https://openapi.rakuten.co.jp/ichibams/api/IchibaItem/Search/20260701"
MIN_REVIEWS = 5  # レビューが少なすぎる商品は選ばない


def search(params: dict, access_key: str) -> dict:
    url = ENDPOINT + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"accessKey": access_key, "User-Agent": "toaru-tailor-site"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as res:
                return json.loads(res.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt < 2:
                time.sleep(5)
                continue
            body = e.read().decode("utf-8", "replace")[:300]
            raise RuntimeError(f"楽天APIがエラーを返しました（{e.code}）: {body}") from None
    raise RuntimeError("楽天APIが混み合っていて応答しませんでした")


def pick(items: list[dict], hits: int) -> list[dict]:
    chosen, shops = [], set()
    for it in items:
        if str(it.get("availability", 1)) != "1":
            continue
        if int(it.get("reviewCount", 0)) < MIN_REVIEWS:
            continue
        if it.get("shopCode") in shops:  # 同じ店の商品ばかりにしない
            continue
        url = it.get("affiliateUrl") or ""
        if not url:
            continue
        images = it.get("mediumImageUrls") or []
        image = images[0] if images else ""
        if isinstance(image, dict):
            image = image.get("imageUrl", "")
        chosen.append(
            {
                "name": it["itemName"][:80],
                "price": int(it["itemPrice"]),
                "review_average": float(it.get("reviewAverage", 0)),
                "review_count": int(it.get("reviewCount", 0)),
                "shop": it.get("shopName", ""),
                "url": url,
                "image": image,
                "item_code": it.get("itemCode", ""),
            }
        )
        shops.add(it.get("shopCode"))
        if len(chosen) >= hits:
            break
    return chosen


def main() -> int:
    app_id = os.environ.get("RAKUTEN_APPLICATION_ID", "").strip()
    access_key = os.environ.get("RAKUTEN_ACCESS_KEY", "").strip()
    affiliate_id = os.environ.get("RAKUTEN_AFFILIATE_ID", "").strip()
    if not (app_id and access_key and affiliate_id):
        print("楽天のキーがまだ登録されていないので、商品の取得は飛ばします。")
        return 0

    cfg = load_config()
    today = today_jst(cfg)
    PRODUCTS_DIR.mkdir(parents=True, exist_ok=True)
    failures = 0
    for md in sorted((ROOT / "articles").glob("*.md")):
        meta, _ = parse_front_matter(md.read_text(encoding="utf-8"))
        keyword = meta.get("rakuten_keyword")
        if not keyword or dt.date.fromisoformat(meta["date"]) > today:
            continue
        hits = int(meta.get("rakuten_hits", 3))
        params = {
            "applicationId": app_id,
            "affiliateId": affiliate_id,
            "keyword": keyword,
            "formatVersion": 2,
            "hits": 30,
            "sort": "-reviewCount",
            "availability": 1,
            "imageFlag": 1,
        }
        if meta.get("rakuten_min_price"):
            params["minPrice"] = int(meta["rakuten_min_price"])
        if meta.get("rakuten_max_price"):
            params["maxPrice"] = int(meta["rakuten_max_price"])
        try:
            data = search(params, access_key)
        except RuntimeError as e:
            print(f"{md.name}: {e}")
            failures += 1
            continue
        raw = data.get("Items") or data.get("items") or []
        raw = [r.get("Item", r.get("item", r)) if isinstance(r, dict) else r for r in raw]
        items = pick(raw, hits)
        out = {"checked_on": today.isoformat(), "keyword": keyword, "items": items}
        (PRODUCTS_DIR / f"{meta['slug']}.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"{md.name}: {len(items)} 件")
        time.sleep(1.2)  # 同じ秒にまとめて聞かない
    # 取れなかった記事は「準備中」で出す。全部だめなときだけ止める
    return 1 if failures and not any(PRODUCTS_DIR.glob("*.json")) else 0


if __name__ == "__main__":
    sys.exit(main())
