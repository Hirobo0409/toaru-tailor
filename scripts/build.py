"""サイトを組み立てる。

articles/*.md と pages/*.md を HTML にして _site/ に書き出す。
- 記事の date が今日（日本時間）より先なら、その日が来るまで載せない（予約公開）。
- 記事の本文にある {{products}} の場所に、楽天の商品表を入れる。
  商品データ（_data/products/<slug>.json）が無いときは「準備中」の案内を入れる。
"""
from __future__ import annotations

import datetime as dt
import html
import json
import re
import shutil
import sys
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "_site"
PRODUCTS_DIR = ROOT / "_data" / "products"


def load_config() -> dict:
    return json.loads((ROOT / "site.json").read_text(encoding="utf-8"))


def today_jst(cfg: dict) -> dt.date:
    tz = dt.timezone(dt.timedelta(hours=cfg.get("timezone_offset_hours", 9)))
    return dt.datetime.now(tz).date()


def parse_front_matter(text: str) -> tuple[dict, str]:
    if not text.startswith("---"):
        return {}, text
    _, head, body = text.split("---", 2)
    meta = {}
    for line in head.strip().splitlines():
        if not line.strip() or line.strip().startswith("#"):
            continue
        key, _, value = line.partition(":")
        meta[key.strip()] = value.strip()
    return meta, body.lstrip("\n")


def render_markdown(text: str, base_path: str) -> str:
    out = markdown.markdown(text, extensions=["tables", "sane_lists"])
    # サイト内リンク（/ で始まるもの）に公開先のパスを付ける
    out = re.sub(r'(href|src)="/(?!/)', lambda m: f'{m.group(1)}="{base_path}/', out)
    out = out.replace("<table>", '<div class="table-wrap"><table>').replace("</table>", "</table></div>")
    return out


def format_date_ja(d: dt.date) -> str:
    return f"{d.year}年{d.month}月{d.day}日"


def products_html(slug: str) -> str:
    path = PRODUCTS_DIR / f"{slug}.json"
    if not path.exists():
        return (
            '<p class="checked-on">商品の一覧は準備中です。'
            "楽天市場の商品情報を自動で取り込めるようになりしだい、ここに表示されます。</p>"
        )
    data = json.loads(path.read_text(encoding="utf-8"))
    items = data.get("items", [])
    if not items:
        return '<p class="checked-on">条件に合う商品が見つからなかったため、今は表示していません。</p>'
    rows = []
    for it in items:
        img = it.get("image") or ""
        img_html = f'<img src="{html.escape(img)}" alt="" loading="lazy">' if img else ""
        name = html.escape(it["name"])
        # 手で集めた商品は、何の値段かを書いた price_label を優先する（例：1本 748円）
        if it.get("price_label"):
            price = html.escape(it["price_label"])
        else:
            price = f'{int(it["price"]):,}円'
        if it.get("review_count"):
            review = f'{float(it["review_average"]):.2f}（{int(it["review_count"]):,}件）'
        else:
            review = "まだありません"
        shop = html.escape(it.get("shop", ""))
        url = html.escape(it["url"])
        rows.append(
            "<tr>"
            f"<td>{img_html}{name}</td>"
            f"<td>{price}</td>"
            f"<td>{review}</td>"
            f"<td>{shop}</td>"
            f'<td><a class="btn" href="{url}" target="_blank" rel="sponsored noopener">楽天で見る</a></td>'
            "</tr>"
        )
    checked = data.get("checked_on", "")
    try:
        checked = format_date_ja(dt.date.fromisoformat(checked))
    except ValueError:
        pass
    return (
        '<div class="table-wrap"><table><thead><tr>'
        "<th>商品</th><th>価格</th><th>レビュー</th><th>販売店</th><th></th>"
        "</tr></thead><tbody>" + "".join(rows) + "</tbody></table></div>"
        f'<p class="checked-on">価格・在庫・レビューは {checked} 時点の楽天市場の情報です。'
        "購入の前にリンク先で最新の情報をご確認ください。</p>"
    )


def og_image_url(cfg: dict, slug: str | None = None) -> str:
    name = "default.png"
    if slug and (ROOT / "assets" / "ogp" / f"{slug}.png").exists():
        name = f"{slug}.png"
    return f'{cfg["base_url"]}/assets/ogp/{name}'


def page(cfg: dict, template: str, *, title: str, description: str, path: str, body: str, og_type="article", og_image: str | None = None) -> str:
    base = cfg["base_path"]
    full_title = title if title == cfg["title"] else f'{title}｜{cfg["title"]}'
    values = {
        "page_title": html.escape(full_title),
        "description": html.escape(description),
        "canonical": cfg["base_url"] + path,
        "og_type": og_type,
        "og_image": og_image or og_image_url(cfg),
        "site_title": html.escape(cfg["title"]),
        "site_subtitle": html.escape(cfg["subtitle"]),
        "base": base,
        "body": body,
        "year": str(today_jst(cfg).year),
    }
    out = template
    for k, v in values.items():
        out = out.replace("{{" + k + "}}", v)
    return out


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def main() -> int:
    cfg = load_config()
    base = cfg["base_path"]
    today = today_jst(cfg)
    template = (ROOT / "templates" / "base.html").read_text(encoding="utf-8")

    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    shutil.copytree(ROOT / "assets", OUT / "assets")

    articles = []
    for md in sorted((ROOT / "articles").glob("*.md")):
        meta, body = parse_front_matter(md.read_text(encoding="utf-8"))
        date = dt.date.fromisoformat(meta["date"])
        if date > today:
            print(f"予約中（{meta['date']} に公開）: {md.name}")
            continue
        slug = meta["slug"]
        content = render_markdown(body.replace("{{products}}", "PRODUCTS_PLACEHOLDER"), base)
        content = content.replace("<p>PRODUCTS_PLACEHOLDER</p>", products_html(slug))
        title = meta["title"]
        article_html = (
            '<article>'
            f'<h1><span class="pr-label">【PR】</span>{html.escape(title)}</h1>'
            f'<p class="meta">{format_date_ja(date)} ・ {html.escape(meta.get("category", ""))}</p>'
            f'<div class="pr-notice" id="pr-disclosure">{html.escape(cfg["pr_disclosure"])}</div>'
            f"{content}"
            f'<p class="byline">書いた人：{html.escape(cfg["author"])}</p>'
            "</article>"
        )
        path = f"/articles/{slug}/"
        write(
            OUT / "articles" / slug / "index.html",
            page(
                cfg, template, title=f"【PR】{title}", description=meta.get("description", ""), path=path, body=article_html,
                og_image=og_image_url(cfg, slug),
            ),
        )
        articles.append({"title": title, "date": date, "path": path, "description": meta.get("description", "")})
        print(f"記事: {md.name}")

    for md in sorted((ROOT / "pages").glob("*.md")):
        meta, body = parse_front_matter(md.read_text(encoding="utf-8"))
        slug = meta["slug"]
        content = f'<h1>{html.escape(meta["title"])}</h1>' + render_markdown(body, base)
        write(
            OUT / slug / "index.html",
            page(cfg, template, title=meta["title"], description=meta.get("description", ""), path=f"/{slug}/", body=content, og_type="website"),
        )

    articles.sort(key=lambda a: a["date"], reverse=True)
    items = "".join(
        f'<li><a href="{base}{a["path"]}">【PR】{html.escape(a["title"])}</a>'
        f'<p>{format_date_ja(a["date"])} ・ {html.escape(a["description"])}</p></li>'
        for a in articles
    )
    index_body = (
        f'<p>{html.escape(cfg["subtitle"])}を、仕立ての現場の目線で書いています。</p>'
        f'<ul class="article-list">{items}</ul>'
    )
    write(OUT / "index.html", page(cfg, template, title=cfg["title"], description=cfg["subtitle"], path="/", body=index_body, og_type="website"))
    write(
        OUT / "404.html",
        page(cfg, template, title="ページが見つかりません", description="", path="/404.html",
             body=f'<h1>ページが見つかりません</h1><p><a href="{base}/">記事一覧へ戻る</a></p>', og_type="website"),
    )

    urls = ["/", "/about/", "/policy/"] + [a["path"] for a in articles]
    sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    sitemap += "".join(f"  <url><loc>{cfg['base_url']}{u}</loc></url>\n" for u in urls)
    sitemap += "</urlset>\n"
    write(OUT / "sitemap.xml", sitemap)
    write(OUT / "robots.txt", f"User-agent: *\nAllow: /\nSitemap: {cfg['base_url']}/sitemap.xml\n")

    feed_items = "".join(
        "<item>"
        f"<title>【PR】{html.escape(a['title'])}</title>"
        f"<link>{cfg['base_url']}{a['path']}</link>"
        f"<guid>{cfg['base_url']}{a['path']}</guid>"
        f"<pubDate>{dt.datetime.combine(a['date'], dt.time(6, 0), dt.timezone(dt.timedelta(hours=9))).strftime('%a, %d %b %Y %H:%M:%S %z')}</pubDate>"
        f"<description>{html.escape(a['description'])}</description>"
        "</item>"
        for a in articles[:20]
    )
    feed = (
        '<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel>'
        f"<title>{html.escape(cfg['title'])}</title><link>{cfg['base_url']}/</link>"
        f"<description>{html.escape(cfg['subtitle'])}</description><language>ja</language>"
        f"{feed_items}</channel></rss>\n"
    )
    write(OUT / "feed.xml", feed)
    print(f"公開する記事: {len(articles)} 本")
    return 0


if __name__ == "__main__":
    sys.exit(main())
