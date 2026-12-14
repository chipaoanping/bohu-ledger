"""把宅配的商品與設定從 Firestore 抓下來，存成靜態檔，官網直接讀檔案，不再每位客人都讀資料庫。
由 GitHub Actions 定時執行（.github/workflows/shop-catalog.yml）。"""
import base64, hashlib, json, os, re, sys, urllib.parse, urllib.request

PROJECT = "butwho9527"
KEY = "AIzaSyCGwXWPKVAb0ipDqyfMjNh-lO0f3ngrh2w"
BASE = f"https://firestore.googleapis.com/v1/projects/{PROJECT}/databases/(default)/documents"
OUT = os.path.join(os.path.dirname(__file__), "..", "shop", "data")

def get(path, params=None):
    q = [("key", KEY)] + list(params or [])
    with urllib.request.urlopen(f"{BASE}/{path}?{urllib.parse.urlencode(q)}", timeout=60) as r:
        return json.load(r)

def val(v):
    if v is None: return None
    for k in ("stringValue", "booleanValue", "timestampValue"):
        if k in v: return v[k]
    if "integerValue" in v: return int(v["integerValue"])
    if "doubleValue" in v: return v["doubleValue"]
    if "nullValue" in v: return None
    if "arrayValue" in v: return [val(x) for x in v["arrayValue"].get("values", [])]
    if "mapValue" in v: return obj(v["mapValue"].get("fields"))
    return None

def obj(f): return {k: val(v) for k, v in (f or {}).items()}

def save_img(data, name):
    """data: URL 轉成檔案；已是路徑或網址就原樣回傳。"""
    if not isinstance(data, str) or not data: return ""
    m = re.match(r"data:image/(\w+);base64,(.*)", data, re.S)
    if not m: return data
    ext = {"jpeg": "jpg"}.get(m.group(1), m.group(1))
    raw = base64.b64decode(m.group(2))
    fn = f"{name}-{hashlib.md5(raw).hexdigest()[:8]}.{ext}"
    os.makedirs(os.path.join(OUT, "img"), exist_ok=True)
    p = os.path.join(OUT, "img", fn)
    if not os.path.exists(p):
        open(p, "wb").write(raw)
    return f"data/img/{fn}"

def main():
    try:
        settings = obj(get("shop_settings/main").get("fields"))
        docs = get("shop_products", [("pageSize", "300")]).get("documents", [])
    except Exception as e:
        print("讀取失敗，保留現有檔案：", e); return 0
    products, used = [], set()
    for d in docs:
        p = obj(d.get("fields")); p["id"] = d["name"].split("/")[-1]
        if not p.get("active"): continue
        p["image"] = save_img(p.get("image"), f"p-{p['id']}")
        p["descImg"] = save_img(p.get("descImg"), f"d-{p['id']}")
        used.update(x for x in (p["image"], p["descImg"]) if x.startswith("data/img/"))
        products.append(p)
    products.sort(key=lambda p: (p.get("sort") if isinstance(p.get("sort"), (int, float)) else 99))
    qr = save_img(settings.pop("lineQr", ""), "qr")
    if qr.startswith("data/img/"): used.add(qr)
    settings["lineQr"] = qr
    os.makedirs(OUT, exist_ok=True)
    json.dump({"settings": settings, "products": products}, open(os.path.join(OUT, "catalog.json"), "w"), ensure_ascii=False, indent=1, sort_keys=True)
    # 清掉不再使用的舊圖
    d = os.path.join(OUT, "img")
    for fn in os.listdir(d) if os.path.isdir(d) else []:
        if f"data/img/{fn}" not in used: os.remove(os.path.join(d, fn))
    print(f"商品 {len(products)} 項已更新")
    return 0

if __name__ == "__main__":
    sys.exit(main())
