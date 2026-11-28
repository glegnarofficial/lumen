"""Preisvergleich über mehrere Quellen – mit echten Preisen in deiner Währung.

Quellen (alle laufen parallel):
  * Steam        – Store-Suche, echte Euro-Preise, Tags, Filter (gratis, Angebote, Preisgrenze). Kein Key nötig.
  * GOG          – offizieller Katalog, echte Euro-Preise, Genres. Kein Key nötig.
  * Epic Games   – aktuelle und kommende Gratis-Spiele. Kein Key nötig.
  * IsThereAnyDeal (optional, kostenloser Key) – 50+ weitere offizielle Shops in Euro.
  * CheapShark   (optional) – weitere Shops wie Humble oder Fanatical; Preise aus US-Dollar umgerechnet (≈).
Es werden nur offizielle Shops und autorisierte Händler gelistet, keine Graumarkt-Keyshops.
"""
from __future__ import annotations

import html
import json
import re
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from difflib import SequenceMatcher

import net

_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36",
    "Accept": "application/json, text/html;q=0.9, */*;q=0.8",
    "Accept-Language": "de-DE,de;q=0.9,en;q=0.7",
}
CACHE_SECONDS = 600

COUNTRIES = {  # Land -> (Währung, Sprache)
    "DE": ("EUR", "de"), "AT": ("EUR", "de"), "NL": ("EUR", "nl"),
    "CH": ("CHF", "de"), "GB": ("GBP", "en"), "US": ("USD", "en"),
}

# key, Anzeigename, Steam-Tag-ID, Stichwörter für GOG/ITAD
TAGS = [
    ("action", "Action", 19, ["action"]),
    ("adventure", "Abenteuer", 21, ["adventure", "abenteuer"]),
    ("rpg", "Rollenspiel", 122, ["rpg", "role-playing", "rollenspiel"]),
    ("strategy", "Strategie", 9, ["strategy", "strategie"]),
    ("shooter", "Shooter", 1774, ["shooter", "fps"]),
    ("simulation", "Simulation", 599, ["simulation"]),
    ("openworld", "Open World", 1695, ["open world", "open-world"]),
    ("survival", "Survival", 1662, ["survival"]),
    ("horror", "Horror", 1667, ["horror"]),
    ("racing", "Rennspiel", 699, ["racing", "rennspiel", "driving"]),
    ("sports", "Sport", 701, ["sport"]),
    ("puzzle", "Puzzle", 1664, ["puzzle"]),
    ("indie", "Indie", 492, ["indie"]),
    ("casual", "Casual", 597, ["casual"]),
    ("coop", "Koop", 1685, ["co-op", "coop", "koop", "kooperativ", "cooperative"]),
    ("multiplayer", "Multiplayer", 3859, ["multiplayer", "mehrspieler", "online pvp", "mmo", "pvp"]),
    ("opensource", "Open Source", None, ["open source", "open-source", "opensource", "free software", "gpl", "foss"]),
]
TAG_KEYS = {t[0] for t in TAGS}
STEAM_TAG_TO_KEY = {t[2]: t[0] for t in TAGS if t[2]}
KEY_TO_STEAM_TAG = {t[0]: t[2] for t in TAGS if t[2]}


class DealError(Exception):
    pass


# =========================================================================== Helfer
LUMEN_UA = "Lumen/2 (Windows game launcher; https://github.com/glegnarofficial/lumen)"


def _request(url: str, body=None, timeout: float = 12, as_text: bool = False):
    data = None
    headers = dict(_HEADERS)
    if "cheapshark.com" in url or "frankfurter" in url:  # diese Dienste wollen eine eindeutige Programmkennung
        headers["User-Agent"] = LUMEN_UA
        headers["Accept"] = "application/json"
    if body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method="POST" if body is not None else "GET")
    try:
        with net.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", "ignore")
    except urllib.error.HTTPError as exc:
        if exc.code in (401, 403):
            raise DealError("Zugriff verweigert (Key ungültig oder Dienst blockiert).") from exc
        raise DealError(f"Fehler {exc.code}") from exc
    except Exception as exc:
        raise DealError("Keine Verbindung") from exc
    if as_text:
        return raw
    try:
        return json.loads(raw)
    except ValueError as exc:
        raise DealError("Unerwartete Antwort") from exc


def norm_title(s: str) -> str:
    s = re.sub(r"[™®©]", "", (s or "").lower())
    s = s.replace("&", "and")
    return re.sub(r"[^a-z0-9]", "", s)


def shop_key(name: str) -> str:
    n = norm_title(name)
    for k in ("steam", "gog", "epic"):
        if n.startswith(k):
            return k
    return n


def tags_from_words(words) -> set:
    text = " | ".join(w.lower() for w in words if w)
    return {key for key, _, _, kws in TAGS if any(kw in text for kw in kws)}


def parse_money(text: str):
    """'59,99€' / '€59.99' / '1.299,00 €' -> float"""
    if not text:
        return None
    m = re.search(r"(\d{1,3}(?:[.\s']\d{3})+|\d+)(?:[,.](\d{2}))?", text)
    if not m:
        return None
    whole = re.sub(r"[.\s']", "", m.group(1))
    return float(f"{whole}.{m.group(2) or '00'}")


def offer(shop, price, regular=None, cut=0, url=None, currency="EUR", source="", approx=False, drm="", voucher=None):
    if regular is not None and price is not None and regular < price:
        regular = price
    if not cut and regular and price is not None and regular > 0 and price < regular:
        cut = round((1 - price / regular) * 100)
    return {"shop": shop, "price": price, "regular": regular, "cut": int(cut or 0), "url": url,
            "currency": currency, "source": source, "approx": approx, "drm": drm, "voucher": voucher}


RATING_WORDS = [(95, 500, "Äußerst positiv"), (80, 50, "Sehr positiv"), (80, 0, "Positiv"), (70, 0, "Größtenteils positiv"),
                (40, 0, "Ausgeglichen"), (20, 0, "Größtenteils negativ"), (0, 0, "Negativ")]


def rating_desc(pct, count=0):
    for limit, min_count, word in RATING_WORDS:
        if pct >= limit and (count or 0) >= min_count:
            return word
    return "Negativ"


def make_rating(pct, count, source):
    if pct is None:
        return None
    pct = max(0, min(100, int(round(pct))))
    return {"pct": pct, "count": int(count or 0), "source": source, "desc": rating_desc(pct, count)}


def parse_steam_tooltip(text):
    if not text:
        return None
    t = html.unescape(html.unescape(text))
    pm = re.search(r"(\d{1,3})\s?%", t)
    if not pm:
        return None
    nums = [int(re.sub(r"[.,\s]", "", n)) for n in re.findall(r"\d{1,3}(?:[.,\s]\d{3})+|\d+", t)]
    nums = [n for n in nums if n != int(pm.group(1))] or [0]
    return make_rating(int(pm.group(1)), max(nums), "Steam")


def steam_images(appid):
    return [f"https://shared.cloudflare.steamstatic.com/store_item_assets/steam/apps/{appid}/header.jpg",
            f"https://cdn.cloudflare.steamstatic.com/steam/apps/{appid}/header.jpg"]


# =========================================================================== Steam
_STEAM_ROW = re.compile(r'<a\s[^>]*class="search_result_row[^"]*"[^>]*>.*?</a>', re.S)


def _attr(tag, name):
    m = re.search(name + r'="([^"]*)"', tag)
    return html.unescape(m.group(1)) if m else None


def parse_steam_rows(results_html: str, currency: str):
    items = []
    for m in _STEAM_ROW.finditer(results_html or ""):
        row = m.group(0)
        head = row[: row.index(">") + 1]
        appid = _attr(head, "data-ds-appid")
        if not appid or "," in appid:  # Pakete/Bundles überspringen
            continue
        tm = re.search(r'<span class="title">(.*?)</span>', row, re.S)
        if not tm:
            continue
        title = html.unescape(re.sub(r"<[^>]+>", "", tm.group(1))).strip()
        url = (_attr(head, "href") or f"https://store.steampowered.com/app/{appid}/").split("?")[0]
        try:
            tag_ids = json.loads(_attr(head, "data-ds-tagids") or "[]")
        except ValueError:
            tag_ids = []
        price = regular = None
        cut = 0
        pf = re.search(r'data-price-final="(\d+)"', row)
        if pf:
            price = int(pf.group(1)) / 100
            dm = re.search(r'data-discount="(\d+)"', row)
            cut = int(dm.group(1)) if dm else 0
            om = re.search(r'discount_original_price">([^<]+)<', row)
            regular = parse_money(om.group(1)) if om else price
        elif re.search(r"(Free to Play|Kostenlos|Free)</div>", row):
            price = regular = 0.0
        images = []
        im = re.search(r'<img[^>]+src="([^"]+)"', row)
        if im and "steamstatic" in im.group(1):
            src = html.unescape(im.group(1)).split("?")[0]
            images.append(re.sub(r"/[^/]+\.jpg$", "/header.jpg", src))      # echtes (ggf. gehashtes) Verzeichnis
            images.append(re.sub(r"/[^/]+\.jpg$", "/capsule_231x87.jpg", src))
        images += [u for u in steam_images(appid) if u not in images]
        rm = re.search(r'search_review_summary[^"]*"[^>]*data-tooltip-html="([^"]+)"', row)
        items.append({
            "title": title,
            "images": images,
            "rating": parse_steam_tooltip(rm.group(1)) if rm else None,
            "tags": {STEAM_TAG_TO_KEY[t] for t in tag_ids if t in STEAM_TAG_TO_KEY},
            "ids": {"steam": appid},
            "offers": [offer("Steam", price, regular, cut, url, currency, "steam")] if price is not None else [],
        })
    return items


def steam_search(query, f, country, currency):
    p = {"term": query or "", "cc": country.lower(), "l": "german", "category1": "998",
         "infinite": "1", "count": "50", "start": "0", "ndl": "1"}
    if f["price"] == "free":
        p["maxprice"] = "free"
    elif f["price"] != "any":
        p["maxprice"] = f["price"]
    if f["sale"] or f["top"]:
        p["specials"] = "1"
    steam_tags = [str(KEY_TO_STEAM_TAG[t]) for t in f["tags"] if t in KEY_TO_STEAM_TAG]
    if steam_tags:
        p["tags"] = ",".join(steam_tags)
    if f["sort"] == "price":
        p["sort_by"] = "Price_ASC"
    elif f["sort"] == "rating" or f["rating"]:
        p["sort_by"] = "Reviews_DESC"
    elif f["sort"] == "name":
        p["sort_by"] = "Name_ASC"
    elif not query:
        p["sort_by"] = "Reviews_DESC" if not f["top"] else "_ASC"
    data = _request("https://store.steampowered.com/search/results/?" + urllib.parse.urlencode(p))
    return parse_steam_rows(data.get("results_html", ""), currency)


def steam_reviews(appid):
    """Bewertung über Steams Store-API (die alte /appreviews-Adresse liefert inzwischen nur eine Webseite)."""
    payload = {"ids": [{"appid": int(appid)}], "context": {"language": "german", "country_code": "DE"},
               "data_request": {"include_reviews": True}}
    try:
        data = _request("https://api.steampowered.com/IStoreBrowseService/GetItems/v1/?" +
                        urllib.parse.urlencode({"input_json": json.dumps(payload)}))
        item = ((data.get("response") or {}).get("store_items") or [{}])[0]
        rv = (item.get("reviews") or {})
        summary = rv.get("summary_filtered") or rv.get("summary_unfiltered") or {}
        count = summary.get("review_count")
        pct = summary.get("percent_positive")
        if count and pct is not None:
            return make_rating(pct, count, "Steam")
    except (DealError, ValueError, TypeError, IndexError):
        pass
    try:  # Rückfall: alte Schnittstelle, falls sie wieder Daten liefert
        qs = _request(f"https://store.steampowered.com/appreviews/{appid}?" + urllib.parse.urlencode(
            {"json": 1, "language": "all", "purchase_type": "all", "num_per_page": 0, "filter": "summary"})).get("query_summary") or {}
        if qs.get("total_reviews"):
            return make_rating(100 * qs.get("total_positive", 0) / qs["total_reviews"], qs["total_reviews"], "Steam")
    except (DealError, AttributeError):
        pass
    return None


def _screens(d):
    return [{"thumb": x.get("path_thumbnail"), "full": x.get("path_full")}
            for x in (d.get("screenshots") or [])[:8] if x.get("path_full")]


def steam_details(appid, country, currency):
    data = _request("https://store.steampowered.com/api/appdetails?" +
                    urllib.parse.urlencode({"appids": appid, "cc": country.lower(), "l": "german"}))
    entry = (data or {}).get(str(appid)) or {}
    if not entry.get("success"):
        return {}
    d = entry.get("data") or {}
    po = d.get("price_overview")
    off = None
    url = f"https://store.steampowered.com/app/{appid}/"
    if po:
        off = offer("Steam", po.get("final", 0) / 100, po.get("initial", 0) / 100, po.get("discount_percent", 0),
                    url, po.get("currency", currency), "steam")
    elif d.get("is_free"):
        off = offer("Steam", 0.0, 0.0, 0, url, currency, "steam")
    words = [g.get("description", "") for g in d.get("genres", [])] + \
            [c.get("description", "") for c in d.get("categories", [])]
    rating = steam_reviews(appid)
    req = d.get("pc_requirements") if isinstance(d.get("pc_requirements"), dict) else {}
    return {
        "rating": rating,
        "screenshots": _screens(d),
        "requirements": {"minimum": req.get("minimum"), "recommended": req.get("recommended")},
        "offer": off,
        "description": html.unescape(re.sub(r"<[^>]+>", "", d.get("short_description", ""))).strip(),
        "release": (d.get("release_date") or {}).get("date"),
        "developer": ", ".join(d.get("developers") or []),
        "tags": tags_from_words(words),
        "metacritic": (d.get("metacritic") or {}).get("score"),
    }


def steam_info(appid):
    """Systemanforderungen + Bewertung für den Leistungs-Check (englisch, damit der Parser die Angaben sicher liest)."""
    data = _request("https://store.steampowered.com/api/appdetails?" +
                    urllib.parse.urlencode({"appids": appid, "l": "english", "cc": "de"}))
    entry = (data or {}).get(str(appid)) or {}
    d = entry.get("data") or {} if entry.get("success") else {}
    req = d.get("pc_requirements") if isinstance(d.get("pc_requirements"), dict) else {}
    rating = steam_reviews(appid)
    return {"minimum": req.get("minimum"), "recommended": req.get("recommended"), "rating": rating,
            "metacritic": (d.get("metacritic") or {}).get("score"), "name": d.get("name"),
            "screenshots": _screens(d), "description": html.unescape(re.sub(r"<[^>]+>", "", d.get("short_description", ""))).strip()}


def steam_wishlist(steamid):
    """Öffentliche Steam-Wunschliste: [(appid, date_added)]."""
    data = _request("https://api.steampowered.com/IWishlistService/GetWishlist/v1/?" +
                    urllib.parse.urlencode({"steamid": steamid}))
    items = (data.get("response") or {}).get("items") or []
    return [(str(i["appid"]), i.get("date_added")) for i in items if i.get("appid")]


def steam_items(appids):
    """Name + Bild für viele Steam-Spiele auf einmal (Store-API, kein Key nötig)."""
    out = {}
    appids = [str(a) for a in appids]
    for i in range(0, len(appids), 50):
        chunk = appids[i:i + 50]
        payload = {"ids": [{"appid": int(a)} for a in chunk], "context": {"language": "german", "country_code": "DE"},
                   "data_request": {"include_assets": True}}
        try:
            data = _request("https://api.steampowered.com/IStoreBrowseService/GetItems/v1/?" +
                            urllib.parse.urlencode({"input_json": json.dumps(payload)}), timeout=20)
        except DealError:
            continue
        for it in (data.get("response") or {}).get("store_items") or []:
            appid = str(it.get("appid") or it.get("id") or "")
            name = it.get("name")
            if not appid or not name:
                continue
            assets = it.get("assets") or {}
            fmt = assets.get("asset_url_format")
            imgs = []
            if fmt and assets.get("header"):
                imgs.append("https://shared.cloudflare.steamstatic.com/store_item_assets/" + fmt.replace("${FILENAME}", assets["header"]))
            out[appid] = {"name": name, "images": imgs + steam_images(appid)}
    return out


def steam_news(appid, count=4):
    data = _request("https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?" + urllib.parse.urlencode(
        {"appid": appid, "count": count, "maxlength": 240, "format": "json",
         "feeds": "steam_community_announcements"}))  # nur offizielle Ankündigungen/Patchnotes
    items = []
    for n in (data.get("appnews") or {}).get("newsitems") or []:
        text = re.sub(r"\[[^\]]+\]|\{STEAM_CLAN_IMAGE\}[^ ]*|https?://\S+", "", html.unescape(re.sub(r"<[^>]+>", "", n.get("contents", ""))))
        items.append({"title": html.unescape(n.get("title", "")), "date": n.get("date"), "url": n.get("url"),
                      "text": re.sub(r"\s+", " ", text).strip()[:220], "feed": n.get("feedlabel")})
    return items


# =========================================================================== GOG
def _gog_amount(m):
    try:
        return float(m["amount"]) if m and m.get("amount") is not None else None
    except (TypeError, ValueError):
        return None


def parse_gog_products(products, currency):
    items = []
    for prod in products or []:
        pr = prod.get("price") or {}
        price = _gog_amount(pr.get("finalMoney"))
        regular = _gog_amount(pr.get("baseMoney"))
        cut = 0
        if isinstance(pr.get("discount"), str):
            dm = re.search(r"(\d+)", pr["discount"])
            cut = int(dm.group(1)) if dm else 0
        words = []
        for key in ("genres", "tags"):
            for g in prod.get(key) or []:
                if isinstance(g, dict):
                    words += [g.get("name", ""), g.get("slug", "")]
        slug = prod.get("slug", "")
        url = prod.get("storeLink") or (f"https://www.gog.com/de/game/{slug}" if slug else None)
        img = prod.get("coverHorizontal")
        rr = prod.get("reviewsRating")
        items.append({
            "title": prod.get("title", ""),
            "rating": make_rating(rr * 2, 0, "GOG") if isinstance(rr, (int, float)) and rr > 0 else None,
            "images": [img] if img else [],
            "tags": tags_from_words(words),
            "ids": {"gog": str(prod.get("id", ""))},
            "offers": [offer("GOG", price, regular, cut, url, (pr.get("finalMoney") or {}).get("currency", currency), "gog")]
            if price is not None else [],
        })
    return items


def gog_search(query, f, country, currency):
    p = {"limit": "48", "productType": "in:game,pack", "page": "1",
         "countryCode": country, "locale": "de-DE", "currencyCode": currency}
    if query:
        p["query"] = "like:" + query
        p["order"] = "desc:score"
    else:
        p["order"] = "desc:trending"
    if f["price"] == "free":
        p["price"] = "between:0,0"
    elif f["price"] != "any":
        p["price"] = f"between:0,{f['price']}"
    if f["sale"] or f["top"]:
        p["discounted"] = "eq:true"
    if f["sort"] == "price":
        p["order"] = "asc:price"
    elif f["sort"] == "discount":
        p["order"] = "desc:discount"
    try:
        data = _request("https://catalog.gog.com/v1/catalog?" + urllib.parse.urlencode(p))
    except DealError:
        p.pop("order", None)
        data = _request("https://catalog.gog.com/v1/catalog?" + urllib.parse.urlencode(p))
    return parse_gog_products(data.get("products"), currency)


# =========================================================================== Epic (Gratis-Spiele)
def parse_epic_free(data, currency):
    elements = (((data or {}).get("data") or {}).get("Catalog") or {}).get("searchStore", {}).get("elements") or []
    items = []
    for e in elements:
        title = e.get("title", "")
        if not title or "mystery" in title.lower():
            continue
        promos = e.get("promotions") or {}
        now = [o for g in promos.get("promotionalOffers") or [] for o in g.get("promotionalOffers") or []]
        soon = [o for g in promos.get("upcomingPromotionalOffers") or [] for o in g.get("promotionalOffers") or []]
        tp = (e.get("price") or {}).get("totalPrice") or {}
        dec = (tp.get("currencyInfo") or {}).get("decimals", 2)
        original = (tp.get("originalPrice") or 0) / 10 ** dec
        discount_price = (tp.get("discountPrice") or 0) / 10 ** dec
        cur = tp.get("currencyCode") or currency
        if now and discount_price == 0:
            status, start, until = "now", now[0].get("startDate"), now[0].get("endDate")
        elif soon and any((o.get("discountSetting") or {}).get("discountPercentage") == 0 for o in soon):
            status, start, until = "soon", soon[0].get("startDate"), soon[0].get("endDate")
        else:
            continue
        slug = None
        for mp in (e.get("offerMappings") or []) + ((e.get("catalogNs") or {}).get("mappings") or []):
            if mp.get("pageSlug"):
                slug = mp["pageSlug"]
                break
        slug = slug or (e.get("productSlug") or "").replace("/home", "")
        url = f"https://store.epicgames.com/de/p/{slug}" if slug else "https://store.epicgames.com/de/free-games"
        imgs = {k.get("type"): k.get("url") for k in e.get("keyImages") or []}
        img = imgs.get("OfferImageWide") or imgs.get("DieselStoreFrontWide") or imgs.get("Thumbnail")
        price = 0.0 if status == "now" else original
        items.append({
            "title": title,
            "images": [img] if img else [],
            "tags": set(),
            "ids": {"epic": e.get("id", "")},
            "offers": [offer("Epic Games Store", price, original or None, 100 if status == "now" and original else 0,
                             url, cur, "epic")],
            "free": {"status": status, "start": start, "until": until},
        })
    return items


def epic_free(country, lang, currency):
    data = _request("https://store-site-backend-static-ipv4.ak.epicgames.com/freeGamesPromotions?" +
                    urllib.parse.urlencode({"locale": lang, "country": country, "allowCountries": country}))
    return parse_epic_free(data, currency)


# =========================================================================== IsThereAnyDeal
ITAD = "https://api.isthereanydeal.com"


def _itad(key, path, params=None, body=None):
    q = {"key": key, **(params or {})}
    return _request(f"{ITAD}{path}?{urllib.parse.urlencode(q)}", body)


def _itad_offer(d):
    shop = d.get("shop") or {}
    price = d.get("price") or {}
    return offer(shop.get("name", "?"), price.get("amount"), (d.get("regular") or {}).get("amount"),
                 d.get("cut") or 0, d.get("url"), price.get("currency", "EUR"), "itad",
                 drm=", ".join(x.get("name", "") for x in d.get("drm") or [] if isinstance(x, dict)),
                 voucher=d.get("voucher"))


def _itad_img(assets):
    assets = assets or {}
    return assets.get("banner400") or assets.get("banner300") or assets.get("banner600") or assets.get("boxart")


def itad_search(key, query, country):
    if query:
        found = _itad(key, "/games/search/v1", {"title": query, "results": 30})
        games = [g for g in found if g.get("type") in (None, "game")]
        best = {}
        if games:
            ov = _itad(key, "/games/overview/v2", {"country": country}, [g["id"] for g in games])
            best = {p["id"]: _itad_offer(p["current"]) for p in ov.get("prices", []) if p.get("current")}
    else:
        data = _itad(key, "/deals/v2", {"country": country, "limit": 60, "mature": "false"})
        games = [g for g in data.get("list", []) if g.get("type") in (None, "game")]
        best = {g["id"]: _itad_offer(g["deal"]) for g in games if g.get("deal")}
    items = []
    for g in games:
        img = _itad_img(g.get("assets"))
        items.append({
            "title": g.get("title", ""),
            "images": [img] if img else [],
            "tags": set(),
            "ids": {"itad": g["id"], "itad_slug": g.get("slug")},
            "offers": [best[g["id"]]] if g["id"] in best else [],
        })
    return items


def itad_prices(key, itad_id, title, country):
    if not itad_id:
        look = _itad(key, "/games/lookup/v1", {"title": title})
        if not look.get("found"):
            return [], None, None
        itad_id = look["game"]["id"]
        slug = look["game"].get("slug")
    else:
        slug = None
    data = _itad(key, "/games/prices/v3", {"country": country, "deals": "false"}, [itad_id])
    entry = data[0] if data else {}
    offers = [_itad_offer(d) for d in entry.get("deals", [])]
    low = ((entry.get("historyLow") or {}).get("all") or {}).get("amount")
    return [o for o in offers if o["price"] is not None], low, slug


# =========================================================================== CheapShark (umgerechnet)
CHEAPSHARK = "https://www.cheapshark.com/api/1.0"
_CS_SKIP_STORES = {"1", "7", "25"}  # Steam, GOG, Epic – dafür haben wir echte Euro-Preise
_fx_cache: dict = {}
_cs_stores_cache: dict = {}


def usd_rate(currency):
    if currency == "USD":
        return 1.0
    hit = _fx_cache.get(currency)
    if hit and time.time() - hit[0] < 6 * 3600:
        return hit[1]
    for url in (f"https://api.frankfurter.dev/v1/latest?base=USD&symbols={currency}",
                f"https://api.frankfurter.app/latest?from=USD&to={currency}"):
        try:
            rate = float(_request(url)["rates"][currency])
            _fx_cache[currency] = (time.time(), rate)
            return rate
        except Exception:
            continue
    raise DealError("Kein Wechselkurs verfügbar")


def cheapshark_offers(title, currency):
    found = _request(f"{CHEAPSHARK}/games?{urllib.parse.urlencode({'title': title, 'limit': 10})}")
    target = norm_title(title)
    best, score = None, 0.0
    for g in found:
        s = SequenceMatcher(None, target, norm_title(g.get("external", ""))).ratio()
        if s > score:
            best, score = g, s
    if not best or score < 0.85:
        return []
    if not _cs_stores_cache:
        _cs_stores_cache.update({s["storeID"]: s["storeName"] for s in _request(f"{CHEAPSHARK}/stores") if s.get("isActive", 1)})
    data = _request(f"{CHEAPSHARK}/games?id={best['gameID']}")
    rate = usd_rate(currency)
    out = []
    for d in data.get("deals", []):
        sid = d.get("storeID")
        if sid in _CS_SKIP_STORES or sid not in _cs_stores_cache:
            continue
        price = round(float(d["price"]) * rate, 2)
        regular = round(float(d.get("retailPrice") or 0) * rate, 2) or None
        out.append(offer(_cs_stores_cache[sid], price, regular, round(float(d.get("savings") or 0)),
                         f"https://www.cheapshark.com/redirect?dealID={d['dealID']}", currency, "cheapshark", approx=True))
    return out


# =========================================================================== Außerhalb der Stores
def _usd(text):
    v = parse_money(text or "")
    return v


# ---- FreeToGame: Datenbank kostenloser PC-Spiele (Free-to-Play)
_ftg_cache: dict = {}


def freetogame_all():
    hit = _ftg_cache.get("all")
    if hit and time.time() - hit[0] < 6 * 3600:
        return hit[1]
    data = _request("https://www.freetogame.com/api/games?platform=pc", timeout=15)
    _ftg_cache["all"] = (time.time(), data)
    return data


def freetogame_search(query, f, currency):
    q = norm_title(query)
    items = []
    for g in freetogame_all():
        title = g.get("title", "")
        if q and q not in norm_title(title):
            continue
        tags = tags_from_words([g.get("genre", ""), g.get("short_description", "")])
        items.append({
            "title": title,
            "images": [g["thumbnail"]] if g.get("thumbnail") else [],
            "tags": tags,
            "ids": {"ftg": str(g.get("id"))},
            "offers": [offer("Offizielle Seite", 0.0, None, 0, g.get("game_url"), currency, "freetogame")],
            "kind": "f2p",
            "meta": {"description": g.get("short_description"), "publisher": g.get("publisher"),
                     "developer": g.get("developer"), "release": g.get("release_date"), "genre": g.get("genre")},
        })
    return items[:60]


# ---- GamerPower: aktuelle Gratis-Aktionen aller Plattformen
_GP_TITLE = re.compile(r"\s*\((steam|epic games store|epic games|gog|itch\.io|ubisoft|ubisoft connect|ea app|origin|"
                       r"battle\.net|prime gaming|indiegala|microsoft store|xbox)\)\s*", re.I)


def gamerpower_free(currency):
    data = _request("https://www.gamerpower.com/api/giveaways?platform=pc&type=game&sort-by=popularity", timeout=15)
    if not isinstance(data, list):
        return []
    rate = None
    items = []
    for g in data:
        raw = g.get("title", "")
        title = _GP_TITLE.sub(" ", raw)
        title = re.sub(r"\s*(giveaway|key giveaway|free)\s*$", "", title, flags=re.I).strip(" -–")
        title = re.sub(r"^free\s+", "", title, flags=re.I).strip()
        if not title:
            continue
        platforms = [p.strip() for p in (g.get("platforms") or "").split(",") if p.strip() and p.strip().upper() != "PC"]
        shop = platforms[0] if platforms else "Gratis-Aktion"
        worth = _usd(g.get("worth")) if g.get("worth") not in (None, "N/A") else None
        regular = None
        if worth:
            try:
                rate = rate or usd_rate(currency)
                regular = round(worth * rate, 2)
            except DealError:
                regular = None
        end = g.get("end_date")
        until = None if not end or end == "N/A" else end.replace(" ", "T")
        items.append({
            "title": title,
            "images": [u for u in (g.get("image"), g.get("thumbnail")) if u],
            "tags": set(),
            "ids": {"gamerpower": str(g.get("id"))},
            "offers": [offer(shop, 0.0, regular, 100 if regular else 0, g.get("open_giveaway_url"), currency,
                             "gamerpower")],
            "kind": "giveaway",
            "free": {"status": "now", "start": g.get("published_date"), "until": until},
            "meta": {"description": g.get("description"), "instructions": g.get("instructions")},
        })
    return items


# ---- itch.io: Indie-Spiele (viele kostenlos)
_ITCH_CELL = re.compile(r'<div[^>]+data-game_id="(\d+)"[^>]*class="game_cell[^"]*"[^>]*>(.*?)(?=<div[^>]+data-game_id="|\Z)', re.S)
ITCH_TAGS = {"action": "action", "adventure": "adventure", "rpg": "rpg", "strategy": "strategy", "shooter": "shooter",
             "simulation": "simulation", "openworld": "open-world", "survival": "survival", "horror": "horror",
             "racing": "racing", "sports": "sports", "puzzle": "puzzle", "casual": "casual", "coop": "co-op",
             "multiplayer": "multiplayer", "indie": "indie"}


def parse_itch(html_text, currency):
    rate = None
    items = []
    for gid, cell in _ITCH_CELL.findall(html_text or ""):
        tm = re.search(r'<a[^>]+class="title game_link"[^>]*href="([^"]+)"[^>]*>(.*?)</a>', cell, re.S) or \
             re.search(r'<a[^>]+href="([^"]+)"[^>]*class="title game_link"[^>]*>(.*?)</a>', cell, re.S)
        if not tm:
            continue
        url, title = html.unescape(tm.group(1)), html.unescape(re.sub(r"<[^>]+>", "", tm.group(2))).strip()
        im = re.search(r'data-lazy_src="([^"]+)"', cell) or re.search(r'<img[^>]+src="([^"]+)"', cell)
        desc = re.search(r'class="game_text"[^>]*title="([^"]*)"', cell)
        genre = re.search(r'class="game_genre"[^>]*>([^<]*)<', cell)
        pm = re.search(r'class="price_value"[^>]*>([^<]*)<', cell)
        price = 0.0
        approx = False
        if pm and parse_money(pm.group(1)):
            try:
                rate = rate or usd_rate(currency)
                price = round(parse_money(pm.group(1)) * rate, 2)
                approx = True
            except DealError:
                continue
        sale = re.search(r'class="sale_tag"[^>]*>\s*-?(\d+)%', cell)
        items.append({
            "title": title,
            "images": [html.unescape(im.group(1))] if im else [],
            "tags": tags_from_words([genre.group(1) if genre else "", "indie"]),
            "ids": {"itch": gid},
            "offers": [offer("itch.io", price, None, int(sale.group(1)) if sale else 0, url, currency, "itch", approx=approx)],
            "kind": "indie",
            "meta": {"description": html.unescape(desc.group(1)) if desc else None,
                     "genre": genre.group(1).strip() if genre else None},
        })
    return items


def itch_search(query, f, currency):
    if query:
        url = "https://itch.io/search?" + urllib.parse.urlencode({"q": query, "classification": "game"})
    else:
        path = "games"
        if f["price"] == "free":
            path += "/free"
        elif f["sale"]:
            path += "/on-sale"
        path += "/platform-windows"
        tag = next((ITCH_TAGS[t] for t in f["tags"] if t in ITCH_TAGS), None)
        if tag:
            path += f"/tag-{tag}"
        url = f"https://itch.io/{path}"
    return parse_itch(_request(url, as_text=True, timeout=15), currency)


# ---- GitHub: Open-Source-Spiele
GH_TOPICS = {"rpg": "rpg", "strategy": "strategy-game", "shooter": "fps", "racing": "racing-game",
             "puzzle": "puzzle-game", "simulation": "simulation-game", "survival": "survival-game",
             "horror": "horror-game", "multiplayer": "multiplayer-game", "action": "action-game",
             "adventure": "adventure-game", "openworld": "open-world"}
_EXCLUDE = " -topic:game-engine -topic:awesome-list -topic:awesome -topic:tutorial -topic:framework -topic:library"


def github_search(query, f, currency):
    topic = next((GH_TOPICS[t] for t in f["tags"] if t in GH_TOPICS), None)
    if query:
        q = f"{query} in:name,description,topics topic:game"
    else:
        q = "topic:open-source-game stars:>200" if not topic else "stars:>100"
    if topic:
        q += f" topic:{topic}"
    q += _EXCLUDE
    data = _request("https://api.github.com/search/repositories?" +
                    urllib.parse.urlencode({"q": q, "sort": "stars", "order": "desc", "per_page": 40}))
    items = []
    for r in data.get("items", []):
        if r.get("archived") and r.get("stargazers_count", 0) < 500:
            continue
        name = r.get("name", "")
        title = re.sub(r"[-_]+", " ", name).strip()
        title = title[:1].upper() + title[1:]
        topics = r.get("topics") or []
        items.append({
            "title": title,
            "images": [f"https://opengraph.githubassets.com/1/{r['full_name']}"],
            "tags": tags_from_words(topics + [r.get("description") or ""]) | {"opensource"},
            "ids": {"github": r["full_name"]},
            "offers": [offer("GitHub", 0.0, None, 0, r.get("html_url"), currency, "github")],
            "kind": "opensource",
            "meta": {"description": r.get("description"), "stars": r.get("stargazers_count"),
                     "language": r.get("language"), "license": (r.get("license") or {}).get("spdx_id"),
                     "homepage": r.get("homepage") or None, "repo": r["full_name"]},
        })
    return items


# =========================================================================== Zusammenführen
def merge(lists):
    """Führt Treffer verschiedener Quellen über den normalisierten Titel zusammen."""
    merged: dict[str, dict] = {}
    for rank_list, items in enumerate(lists):
        for pos, it in enumerate(items):
            k = norm_title(it["title"])
            if not k:
                continue
            e = merged.get(k)
            if not e:
                e = merged[k] = {"key": k, "title": it["title"], "images": [], "tags": set(), "ids": {},
                                 "offers": [], "rank": pos, "free": None, "kinds": set(), "meta": {}}
            e["images"] += [i for i in it["images"] if i not in e["images"]]
            e["tags"] |= set(it["tags"])
            for idk, idv in it["ids"].items():
                e["ids"].setdefault(idk, idv)
            have = {shop_key(o["shop"]) for o in e["offers"]}
            e["offers"] += [o for o in it["offers"] if shop_key(o["shop"]) not in have]
            e["rank"] = min(e["rank"], pos)
            if it.get("free"):
                e["free"] = it["free"]
            e["kinds"].add(it.get("kind", "store"))
            r = it.get("rating")
            if r and (not e.get("rating") or r["count"] > e["rating"]["count"]):
                e["rating"] = r
            for mk, mv in (it.get("meta") or {}).items():
                if mv and not e["meta"].get(mk):
                    e["meta"][mk] = mv
    return list(merged.values())


def best_offer(offers):
    exact = [o for o in offers if o["price"] is not None and not o["approx"]]
    pool = exact or [o for o in offers if o["price"] is not None]
    return min(pool, key=lambda o: (o["price"], -o["cut"])) if pool else None


def matches(e, f):
    best = best_offer(e["offers"])
    if f["price"] == "free":
        if not any(o["price"] == 0 for o in e["offers"]):
            return False
    elif f["price"] != "any":
        if not best or best["price"] > float(f["price"]):
            return False
    if f["sale"] and not any(o["cut"] > 0 for o in e["offers"]):
        return False
    if f["tags"] and not set(f["tags"]) <= e["tags"]:
        return False
    if f.get("rating") and (not e.get("rating") or e["rating"]["pct"] < f["rating"]):
        return False
    if f["query"] and e.get("kinds", {"store"}) <= {"store"}:
        words = [w for w in re.split(r"\s+", f["query"].lower()) if w]
        t = norm_title(e["title"])
        if not all(norm_title(w) in t for w in words) and SequenceMatcher(None, norm_title(f["query"]), t).ratio() < 0.6:
            return False
    return True


def sort_results(items, f):
    if f["sort"] == "price":
        items.sort(key=lambda e: (best_offer(e["offers"]) or {"price": 1e9})["price"])
    elif f["sort"] == "discount":
        items.sort(key=lambda e: -max([o["cut"] for o in e["offers"]] or [0]))
    elif f["sort"] == "name":
        items.sort(key=lambda e: e["title"].lower())
    elif f["sort"] == "rating":
        items.sort(key=lambda e: (-(e.get("rating") or {}).get("pct", -1), -(e.get("rating") or {}).get("count", 0)))
    else:  # Relevanz: gute Position + in mehreren Shops verfügbar
        items.sort(key=lambda e: (e["rank"] - 2 * (len(e["offers"]) - 1), e["title"].lower()))
    return items


def public(e):
    best = best_offer(e["offers"])
    return {
        "key": e["key"],
        "title": e["title"],
        "images": e["images"],
        "tags": [t[0] for t in TAGS if t[0] in e["tags"]],
        "best": best,
        "shops": sorted({o["shop"] for o in e["offers"]}),
        "free": e.get("free"),
        "kinds": sorted(e.get("kinds") or {"store"}),
        "meta": {k: v for k, v in (e.get("meta") or {}).items() if k in ("stars", "license", "language", "genre")},
        "rating": e.get("rating"),
        "appid": e["ids"].get("steam"),
    }


# Quellen, die der Nutzer im Shop einzeln an- und ausschalten kann
SOURCE_INFO = [
    # key, Name in den Ergebnissen, Gruppe, Beschreibung
    ("steam", "Steam", "shops", "Preise, Angebote, Bewertungen"),
    ("gog", "GOG", "shops", "DRM-freie Spiele, Angebote"),
    ("epic", "Epic", "shops", "Gratis-Aktionen der Woche"),
    ("itad", "IsThereAnyDeal", "shops", "Über 30 Shops, Bestpreis-Verlauf"),
    ("cheapshark", "CheapShark", "shops", "Weitere Shops, Preise ≈ umgerechnet"),
    ("itch", "itch.io", "indie", "Indie-Spiele, viele gratis"),
    ("freetogame", "FreeToGame", "indie", "Free-to-Play-Spiele"),
    ("gamerpower", "GamerPower", "indie", "Gratis-Aktionen aller Shops"),
    ("github", "GitHub", "opensource", "Open-Source-Spiele"),
]
SOURCE_KEY = {name: key for key, name, _, _ in SOURCE_INFO}


class Deals:
    def __init__(self, settings_getter):
        self._settings = settings_getter
        self._cache: dict[str, tuple[float, object]] = {}
        self._index: dict[str, dict] = {}
        self._lock = threading.Lock()
        self._pool = ThreadPoolExecutor(max_workers=6)
        self.rating_lookup = None  # wird von app.py gesetzt (Bewertungen aus dem Cache)

    # ------------------------------------------------------------------ Einstellungen
    @property
    def key(self):
        return (self._settings().get("itad_key") or "").strip()

    @property
    def country(self):
        c = (self._settings().get("country") or "DE").upper()
        return c if c in COUNTRIES else "DE"

    @property
    def currency(self):
        return COUNTRIES[self.country][0]

    @property
    def lang(self):
        return COUNTRIES[self.country][1]

    @property
    def use_cheapshark(self):
        return self._settings().get("cheapshark", True)

    def clear_cache(self):
        self._cache.clear()

    @property
    def disabled(self) -> set:
        off = set(self._settings().get("sources_off") or [])
        if not self.use_cheapshark:
            off.add("cheapshark")
        if not self.key:
            off.add("itad")
        return off

    def enabled(self, key) -> bool:
        return key not in self.disabled

    def sources(self):
        off = self.disabled
        return {key: key not in off for key, *_ in SOURCE_INFO}

    def source_list(self):
        off = set(self._settings().get("sources_off") or [])
        if not self.use_cheapshark:
            off.add("cheapshark")
        return [{"key": key, "name": name, "group": group, "desc": desc,
                 "on": key not in off and (key != "itad" or bool(self.key)),
                 "needsKey": key == "itad" and not self.key}
                for key, name, group, desc in SOURCE_INFO]

    def _cached(self, key, fn):
        hit = self._cache.get(key)
        if hit and time.time() - hit[0] < CACHE_SECONDS:
            return hit[1]
        value = fn()
        self._cache[key] = (time.time(), value)
        return value

    def _remember(self, entries):
        with self._lock:
            for e in entries:
                old = self._index.get(e["key"])
                if old:  # Infos aus früheren Suchen behalten
                    for k, v in old["ids"].items():
                        e["ids"].setdefault(k, v)
                    e["free"] = e.get("free") or old.get("free")
                self._index[e["key"]] = e

    def _run(self, tasks: dict, keep=()):
        off = self.disabled
        tasks = {n: fn for n, fn in tasks.items() if n in keep or SOURCE_KEY.get(n, n) not in off}
        futures = {name: self._pool.submit(fn) for name, fn in tasks.items()}
        results, status = {}, []
        for name, fut in futures.items():
            try:
                results[name] = fut.result(timeout=20)
                status.append({"name": name, "ok": True, "count": len(results[name])})
            except Exception as exc:
                results[name] = []
                status.append({"name": name, "ok": False, "error": str(exc)})
        return results, status

    # ------------------------------------------------------------------ Suche
    @staticmethod
    def normalize_filters(raw):
        raw = raw or {}
        price = str(raw.get("price") or "any")
        if price not in ("any", "free", "5", "10", "20", "30"):
            price = "any"
        f = {
            "query": (raw.get("query") or "").strip()[:100],
            "price": price,
            "sale": bool(raw.get("sale")),
            "tags": [t for t in (raw.get("tags") or []) if t in TAG_KEYS][:5],
            "sort": raw.get("sort") if raw.get("sort") in ("relevance", "price", "discount", "name", "rating") else "relevance",
            "scope": raw.get("scope") if raw.get("scope") in ("all", "shops", "indie", "opensource") else "all",
            "rating": int(raw.get("rating") or 0) if str(raw.get("rating") or 0) in ("0", "70", "80", "90") else 0,
        }
        f["top"] = (not f["query"] and f["price"] == "any" and not f["sale"] and not f["tags"] and not f["rating"]
                    and f["scope"] in ("all", "shops"))
        return f

    def search(self, raw_filters):
        f = self.normalize_filters(raw_filters)
        ck = json.dumps([f, self.country, bool(self.key), sorted(self.disabled)], sort_keys=True)
        return self._cached("s:" + ck, lambda: self._search(f))

    def _search(self, f):
        q, country, cur, scope = f["query"], self.country, self.currency, f["scope"]
        tasks = {}
        if scope in ("all", "shops"):
            tasks["Steam"] = lambda: steam_search(q, f, country, cur)
            tasks["GOG"] = lambda: gog_search(q, f, country, cur)
            if self.key and not f["tags"]:  # ITAD liefert keine Genres
                tasks["IsThereAnyDeal"] = lambda: itad_search(self.key, q, country)
            if f["top"] or f["price"] == "free":
                tasks["Epic"] = lambda: epic_free(country, self.lang, cur)
        if scope == "indie" or (scope == "all" and not f["top"]):
            tasks["itch.io"] = lambda: itch_search(q, f, cur)
            if f["price"] in ("any", "free") and not f["sale"]:
                tasks["FreeToGame"] = lambda: freetogame_search(q, f, cur)
        if scope == "indie" and not q:
            tasks["GamerPower"] = lambda: gamerpower_free(cur)
        if scope == "opensource" or (scope == "all" and q and f["price"] in ("any", "free") and not f["sale"]):
            tasks["GitHub"] = lambda: github_search(q, f, cur)
        results, status = self._run(tasks)
        order = [results.get(n, []) for n in ("Steam", "GOG", "IsThereAnyDeal", "Epic", "FreeToGame", "itch.io",
                                               "GamerPower", "GitHub")]
        entries = merge(order)
        self._remember(entries)
        with self._lock:
            entries = [self._index[e["key"]] for e in entries]
        if self.rating_lookup:
            for e in entries:
                if not e.get("rating") and e["ids"].get("steam"):
                    e["rating"] = self.rating_lookup(e["ids"]["steam"])
        if f["top"]:
            entries = [e for e in entries if any(o["cut"] > 0 for o in e["offers"])]
        if scope == "opensource":
            entries = [e for e in entries if "opensource" in e["kinds"]]
        entries = [e for e in entries if matches(e, f)]
        sort_results(entries, f)
        return {"results": [public(e) for e in entries[:150]], "sources": status, "currency": cur}

    def entry(self, key):
        with self._lock:
            e = self._index.get(key)
        return (public(e) | {"ids": dict(e["ids"])}) if e else None

    def free(self):
        def load():
            results, status = self._run({
                "Epic": lambda: epic_free(self.country, self.lang, self.currency),
                "GamerPower": lambda: gamerpower_free(self.currency),
            })
            entries = merge([results.get("Epic", []), results.get("GamerPower", [])])
            self._remember(entries)
            entries = [e for e in entries if e.get("free")]
            entries.sort(key=lambda e: (e["free"]["status"] != "now", "store" not in e["kinds"] and "epic" not in e["ids"], e["title"]))
            return {"results": [public(e) for e in entries[:30]], "currency": self.currency, "sources": status}
        return self._cached(f"free:{self.country}:{sorted(self.disabled)}", load)

    # ------------------------------------------------------------------ Details
    def game(self, key):
        with self._lock:
            e = self._index.get(key)
        if not e:
            raise DealError("Spiel nicht mehr im Speicher – bitte erneut suchen.")
        return self._cached(f"g:{self.country}:{sorted(self.disabled)}:{key}", lambda: self._game(e))

    def _game(self, e):
        country, cur = self.country, self.currency
        tasks = {}
        if e["ids"].get("steam"):
            tasks["Steam"] = lambda: steam_details(e["ids"]["steam"], country, cur)
        store_like = bool({"store", "giveaway"} & set(e.get("kinds") or {"store"})) or bool(e["ids"].get("steam"))
        if self.key and store_like:
            tasks["IsThereAnyDeal"] = lambda: itad_prices(self.key, e["ids"].get("itad"), e["title"], country)
        if self.use_cheapshark and store_like:
            tasks["CheapShark"] = lambda: cheapshark_offers(e["title"], cur)
        results, status = self._run(tasks, keep=("Steam",))  # Steam-Infos (Beschreibung, Bewertung) immer
        steam_on = self.enabled("steam")
        status = [s for s in status if s["name"] != "Steam" or steam_on]

        off = self.disabled
        offers = [o for o in e["offers"] if o.get("source") not in off]
        details = results.get("Steam") or {}
        if isinstance(details, dict) and details.get("offer") and steam_on:
            offers = [details["offer"]] + [o for o in offers if shop_key(o["shop"]) != "steam"]
        history_low, slug = None, e["ids"].get("itad_slug")
        itad = results.get("IsThereAnyDeal")
        if isinstance(itad, tuple):
            itad_offers, history_low, slug2 = itad
            slug = slug or slug2
            have = {shop_key(o["shop"]) for o in offers}
            offers += [o for o in itad_offers if shop_key(o["shop"]) not in have]
        have = {shop_key(o["shop"]) for o in offers}
        offers += [o for o in results.get("CheapShark") or [] if shop_key(o["shop"]) not in have]
        offers = [o for o in offers if o["price"] is not None]
        offers.sort(key=lambda o: (o["approx"], o["price"]))

        tags = set(e["tags"]) | (details.get("tags") or set() if isinstance(details, dict) else set())
        det = details if isinstance(details, dict) else {}
        ratings = []
        steam_r = det.get("rating") or (e.get("rating") if (e.get("rating") or {}).get("source") == "Steam" else None)
        if steam_r:
            ratings.append(steam_r)
            e["rating"] = steam_r if not e.get("rating") or steam_r["count"] >= e["rating"]["count"] else e["rating"]
        if det.get("metacritic"):
            ratings.append({"pct": det["metacritic"], "count": 0, "source": "Metacritic", "desc": "Kritiker"})
        if (e.get("rating") or {}).get("source") == "GOG":
            ratings.append(e["rating"])
        return {
            "key": e["key"],
            "title": e["title"],
            "images": e["images"],
            "tags": [t[0] for t in TAGS if t[0] in tags],
            "description": (details.get("description") if isinstance(details, dict) else None) or e["meta"].get("description"),
            "release": (details.get("release") if isinstance(details, dict) else None) or e["meta"].get("release"),
            "developer": (details.get("developer") if isinstance(details, dict) else None) or e["meta"].get("developer"),
            "meta": e.get("meta") or {},
            "kinds": sorted(e.get("kinds") or {"store"}),
            "metacritic": details.get("metacritic") if isinstance(details, dict) else None,
            "offers": offers,
            "best": best_offer(offers),
            "ratings": ratings,
            "rating": e.get("rating"),
            "appid": e["ids"].get("steam"),
            "requirements": det.get("requirements"),
            "screenshots": det.get("screenshots") or [],
            "historyLow": history_low,
            "currency": cur,
            "free": e.get("free"),
            "page": f"https://isthereanydeal.com/game/{slug}/info/" if slug else None,
            "sources": status,
        }

    def test_key(self, key):
        _itad(key, "/games/search/v1", {"title": "portal", "results": 1})
        return True


def tag_list():
    return [{"key": k, "label": label} for k, label, _, _ in TAGS]
