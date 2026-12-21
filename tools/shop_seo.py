"""依 shop/data/catalog.json 產生搜尋引擎看得懂的內容：
- 每個商品一頁靜態介紹頁 shop/p/<slug>.html（含 Product 結構化資料）
- 宅配首頁的商品一覽與店家結構化資料（寫在 index.html 的標記之間）
- sitemap.xml、robots.txt（放在 shop/ 底下，給 Search Console 提交）
由 GitHub Actions 在同步商品後執行。"""
import html, json, os, re, unicodedata

ROOT = os.path.join(os.path.dirname(__file__), "..")
SHOP = os.path.join(ROOT, "shop")
SITE = "https://chipaoanping.github.io/bohu-ledger/shop/"
LINE = "https://lin.ee/tHLjPKs"
IG = "https://www.instagram.com/but_who2f/"
ADDR = {"@type": "PostalAddress", "streetAddress": "中山路48號2樓", "addressLocality": "恆春鎮",
        "addressRegion": "屏東縣", "postalCode": "946", "addressCountry": "TW"}
SHOP_LD = {"@type": "Bakery", "@id": SITE + "#bakery", "name": "伯虎在二樓 BUT WHO",
           "alternateName": ["伯虎在二樓", "BUT WHO", "恆春伯虎"], "url": SITE,
           "image": SITE + "img/hero.jpg", "telephone": "+886-901-109-527", "address": ADDR,
           "priceRange": "$$", "servesCuisine": ["麵包", "甜點", "可麗露"], "sameAs": [IG, LINE]}

e = lambda s: html.escape(str(s or ""), quote=True)


def split_desc(desc):
    """說明的第一行若是英文品名，拆出來。"""
    lines = [l.strip() for l in str(desc or "").split("\n")]
    en = lines[0] if lines and lines[0] and re.fullmatch(r"[A-Za-zÀ-ÿ0-9 &'’.,\-]+", lines[0]) else ""
    body = "\n".join(lines[1:] if en else lines).strip()
    return en, body


def slug_of(p, used):
    en, _ = split_desc(p.get("desc"))
    s = re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", en).encode("ascii", "ignore").decode().lower()).strip("-") if en else ""
    s = s or p["id"].lower()
    base, n = s, 2
    while s in used:
        s, n = f"{base}-{n}", n + 1
    used.add(s)
    return s


def abs_img(src):
    if not src: return SITE + "img/hero.jpg"
    return src if src.startswith("http") else SITE + src.lstrip("./")


def short(t, n=110):
    t = re.sub(r"\s+", " ", t).strip()
    return t if len(t) <= n else t[: n - 1] + "…"


def product_ld(p, url, en, body):
    return {"@context": "https://schema.org", "@type": "Product", "name": p["name"],
            **({"alternateName": en} if en else {}), "description": short(body or p["name"], 300),
            "image": abs_img(p.get("image")), "url": url, "category": p.get("cat") or "",
            "brand": {"@type": "Brand", "name": "伯虎在二樓 BUT WHO"},
            "offers": {"@type": "Offer", "price": p.get("price"), "priceCurrency": "TWD", "url": url,
                       "availability": "https://schema.org/" + ("OutOfStock" if p.get("soldOut") else "InStock"),
                       "seller": {"@id": SITE + "#bakery"}}}


PAGE = """<!doctype html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#f1ece3">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="product">
<meta property="og:site_name" content="伯虎在二樓 BUT WHO">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{img}">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Noto+Serif+TC:wght@300;400;500&family=Cormorant+Garamond:ital,wght@0,400;1,400&family=Jost:wght@300;400&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../shop.css">
<style>
.pd{{padding:26px var(--pad) 40px;display:grid;gap:22px}}
.pd .ph img{{width:100%;aspect-ratio:4/3;object-fit:cover}}
.pd h1{{font-weight:400;font-size:clamp(22px,4.6vw,28px);letter-spacing:.12em;line-height:1.5}}
.pd .en{{font-family:var(--it);font-style:italic;color:var(--soft);font-size:17px}}
.pd .cat{{font-family:var(--cap);font-size:11px;letter-spacing:.2em;color:var(--soft)}}
.pd .pr{{font-family:var(--it);font-size:28px}}
.pd .body{{font-size:14.5px;line-height:2.05;letter-spacing:.05em;white-space:pre-line}}
.pd .dimg img{{width:100%}}
.pd .act{{display:flex;gap:12px;flex-wrap:wrap}}
.pd .note{{font-size:12.5px;color:var(--soft);letter-spacing:.06em;line-height:1.9}}
.crumb{{padding:16px var(--pad) 0;font-size:12px;letter-spacing:.1em;color:var(--soft)}}
.crumb a{{border-bottom:1px solid var(--line)}}
.more-list{{border-top:1px solid var(--rule);padding:24px var(--pad) 30px}}
.more-list h2{{font-weight:400;font-size:14px;letter-spacing:.28em;margin-bottom:12px}}
.more-list ul{{list-style:none;display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:6px 18px}}
.more-list a{{font-size:13.5px;letter-spacing:.06em;color:var(--soft)}}
.more-list a:hover{{color:var(--ink)}}
</style>
<script type="application/ld+json">{ld}</script>
</head>
<body>
<main class="frame">
  <header class="top">
    <span class="l cap"><span class="dot"></span> Hengchun — Delivery</span>
    <a href="../"><img class="logo" src="../../links/logo.png" alt="伯虎在二樓 Hengchun BUT WHO"></a>
    <a class="r cap" href="{line}">LINE <span class="dot"></span></a>
  </header>
  <nav class="crumb"><a href="../">伯虎宅配</a>　/　{cat}</nav>
  <article class="pd">
    <figure class="ph"><img src="{img_rel}" alt="{name_e}"></figure>
    <div>
      <div class="cat">{cat}</div>
      <h1>{name_e}</h1>
      {en_html}
    </div>
    <div class="pr">{price}</div>
    <div class="body">{body_e}</div>
    {dimg}
    <div class="act">
      <a class="btn" href="../#p-{pid}">{cta}</a>
      <a class="btn ghost" href="../">看全部品項</a>
    </div>
    <p class="note">伯虎在二樓位於屏東恆春中山路百年老屋的二樓。宅配訂購後以 LINE Pay 付款，{ship}</p>
  </article>
  <section class="more-list">
    <h2>其他宅配品項</h2>
    <ul>{others}</ul>
  </section>
  <footer class="foot"><div class="row"><span>伯虎在二樓　屏東縣恆春鎮中山路 48 號 2 樓</span><span><a href="{line}">官方 LINE</a>　<a href="{ig}">@but_who2f</a></span></div></footer>
</main>
</body>
</html>
"""


def money(n):
    try: return f"${int(n):,}"
    except Exception: return ""


def main():
    cat = json.load(open(os.path.join(SHOP, "data", "catalog.json")))
    S, products = cat.get("settings", {}), [p for p in cat.get("products", []) if p.get("active")]
    used, rows = set(), []
    for p in products:
        en, body = split_desc(p.get("desc"))
        rows.append((p, slug_of(p, used), en, body))

    free = S.get("freeShipOver")
    ship = f"烘焙品冷凍宅配，滿 {money(free)} 免運。" if free else "冷凍宅配到府。"
    pdir = os.path.join(SHOP, "p")
    os.makedirs(pdir, exist_ok=True)
    keep = set()
    for p, slug, en, body in rows:
        url = f"{SITE}p/{slug}.html"
        img = p.get("image") or "img/hero.jpg"
        img_rel = img if img.startswith("http") else "../" + img.lstrip("./")
        food = p.get("cat") and "選品" not in p.get("cat")
        title = f"{p['name']}｜恆春伯虎在二樓{' 宅配' if food else ''}"
        desc = short(f"{p['name']}{('（' + en + '）') if en else ''}，{body or p.get('cat') or ''}。伯虎在二樓・恆春百年老屋二樓手作。")
        others = "".join(f'<li><a href="{s}.html">{e(q["name"])}</a></li>' for q, s, _, _ in rows if q is not p)
        dimg = ""
        if p.get("descImg"):
            d = p["descImg"]; d = d if d.startswith("http") else "../" + d.lstrip("./")
            dimg = f'<figure class="dimg"><img src="{e(d)}" alt="{e(p["name"])} 說明圖" loading="lazy"></figure>'
        page = PAGE.format(
            title=e(title), desc=e(desc), url=url, img=e(abs_img(p.get("image"))), img_rel=e(img_rel),
            ld=json.dumps(product_ld(p, url, en, body), ensure_ascii=False).replace("</", "<\\/"),
            line=LINE, ig=IG, cat=e(p.get("cat") or "宅配"), name_e=e(p["name"]),
            en_html=f'<div class="en">{e(en)}</div>' if en else "", price=money(p.get("price")),
            body_e=e(body), dimg=dimg, pid=e(p["id"]),
            cta="售完" if p.get("soldOut") else "訂購這一項 →", ship=ship, others=others)
        fn = f"{slug}.html"; keep.add(fn)
        path = os.path.join(pdir, fn)
        if not os.path.exists(path) or open(path, encoding="utf-8").read() != page:
            open(path, "w", encoding="utf-8").write(page)
    for fn in os.listdir(pdir):
        if fn.endswith(".html") and fn not in keep: os.remove(os.path.join(pdir, fn))

    # 首頁：店家＋商品清單結構化資料、可被搜尋到的品項一覽
    item_list = {"@type": "ItemList", "name": "伯虎在二樓 宅配品項", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "url": f"{SITE}p/{s}.html", "name": p["name"]} for i, (p, s, _, _) in enumerate(rows)]}
    ld = json.dumps({"@context": "https://schema.org", "@graph": [SHOP_LD, item_list]}, ensure_ascii=False).replace("</", "<\\/")
    groups = {}
    for p, s, en, _ in rows: groups.setdefault(p.get("cat") or "其他", []).append((p, s, en))
    lst = "".join(
        f'<div class="ix-g"><h3>{e(g)}</h3><ul>' + "".join(
            f'<li><a href="p/{s}.html">{e(p["name"])}</a><span>{money(p.get("price"))}</span></li>' for p, s, en in items) + "</ul></div>"
        for g, items in groups.items())
    idx_path = os.path.join(SHOP, "index.html")
    idx = open(idx_path, encoding="utf-8").read()
    new = re.sub(r"(<!--SEO-LD-->).*?(<!--/SEO-LD-->)", lambda m: m.group(1) + f'<script type="application/ld+json">{ld}</script>' + m.group(2), idx, flags=re.S)
    new = re.sub(r"(<!--SEO-LIST-->).*?(<!--/SEO-LIST-->)", lambda m: m.group(1) + lst + m.group(2), new, flags=re.S)
    if new != idx: open(idx_path, "w", encoding="utf-8").write(new)

    urls = [SITE] + [f"{SITE}p/{s}.html" for _, s, _, _ in rows]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + \
         "".join(f"  <url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n"
    open(os.path.join(SHOP, "sitemap.xml"), "w").write(sm)
    print(f"SEO：{len(rows)} 個商品頁")


if __name__ == "__main__":
    main()
