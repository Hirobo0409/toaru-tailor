"""公開前の自動チェック。1つでも外れたら失敗で終わり、公開はされない。

見るところ:
  1. 記事ページに【PR】表記とアフィリエイトの開示文があるか
  2. 言い過ぎの表現（rules/ng_words.txt）を使っていないか
  3. 記事の長さが足りているか（site.json の min_article_chars 文字以上）
  4. リンクが生きているか（サイト内は必ず。外のリンクは --links を付けたときだけ）
"""
from __future__ import annotations

import argparse
import re
import sys
import urllib.error
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import OUT, ROOT, load_config, parse_front_matter, today_jst  # noqa: E402
import datetime as dt  # noqa: E402


class LinkCollector(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "a" and a.get("href"):
            self.links.append(a["href"])
        if tag in ("img", "link") and (a.get("src") or a.get("href")):
            if tag == "link" and a.get("rel") in ("canonical", "alternate"):
                return
            self.links.append(a.get("src") or a.get("href"))


def plain_text(md: str) -> str:
    md = md.replace("{{products}}", "")
    md = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", md)
    md = re.sub(r"[#*>`|\-]", "", md)
    return re.sub(r"\s+", "", md)


def load_ng_words() -> list[str]:
    words = []
    for line in (ROOT / "rules" / "ng_words.txt").read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            words.append(line)
    return words


def check_external(url: str) -> str | None:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (link check)"})
    try:
        with urllib.request.urlopen(req, timeout=20):
            return None
    except urllib.error.HTTPError as e:
        if e.code in (404, 410):
            return f"リンク切れ（{e.code}）"
        print(f"  注意: {url} が {e.code} を返しました（リンク切れとは見なしません）")
        return None
    except Exception as e:  # つながらない・名前が引けない
        return f"つながりません（{type(e).__name__}）"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--links", action="store_true", help="外のサイトへのリンクも確かめる")
    args = ap.parse_args()

    cfg = load_config()
    today = today_jst(cfg)
    base = cfg["base_path"]
    errors: list[str] = []
    ng_words = load_ng_words()

    # 1〜3: 記事ごと
    for md in sorted((ROOT / "articles").glob("*.md")):
        meta, body = parse_front_matter(md.read_text(encoding="utf-8"))
        for key in ("title", "slug", "date", "description"):
            if not meta.get(key):
                errors.append(f"{md.name}: 前置きに {key} がありません")
        if not meta.get("slug") or not meta.get("date"):
            continue
        text_all = meta.get("title", "") + meta.get("description", "") + body
        for w in ng_words:
            if w in text_all:
                errors.append(f"{md.name}: 言い過ぎの表現「{w}」を使っています")
        n = len(plain_text(body))
        if n < cfg["min_article_chars"]:
            errors.append(f"{md.name}: 本文が {n} 文字で、{cfg['min_article_chars']} 文字に足りません")
        if dt.date.fromisoformat(meta["date"]) > today:
            continue
        page = OUT / "articles" / meta["slug"] / "index.html"
        if not page.exists():
            errors.append(f"{md.name}: ページが作られていません")
            continue
        html_text = page.read_text(encoding="utf-8")
        if "【PR】" not in html_text.split("</h1>")[0]:
            errors.append(f"{md.name}: 見出しに【PR】がありません")
        if 'id="pr-disclosure"' not in html_text or "アフィリエイト" not in html_text:
            errors.append(f"{md.name}: アフィリエイトの開示文がありません")
        if "{{" in html_text or "PRODUCTS_PLACEHOLDER" in html_text:
            errors.append(f"{md.name}: 置き換え忘れの印が残っています")

    # 4: リンク
    checked: dict[str, str | None] = {}
    for page in sorted(OUT.rglob("*.html")):
        p = LinkCollector()
        p.feed(page.read_text(encoding="utf-8"))
        for link in p.links:
            if link.startswith(("mailto:", "#")):
                continue
            if link.startswith(base + "/") or link == base + "/":
                rel = link[len(base):].split("#")[0].split("?")[0]
                target = OUT / rel.lstrip("/")
                if rel.endswith("/"):
                    target = target / "index.html"
                if not target.exists():
                    errors.append(f"{page.relative_to(OUT)}: サイト内のリンク先がありません → {link}")
            elif link.startswith("/"):
                errors.append(f"{page.relative_to(OUT)}: 公開先のパスが付いていないリンク → {link}")
            elif link.startswith("http") and args.links:
                if link not in checked:
                    checked[link] = check_external(link)
                if checked[link]:
                    errors.append(f"{page.relative_to(OUT)}: {checked[link]} → {link}")

    if errors:
        print("チェックで止めました。直すところ:")
        for e in errors:
            print(" - " + e)
        return 1
    print("チェックはすべて通りました。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
