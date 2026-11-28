"""Schnelle Tests ohne Internet: Parser, Leistungstabellen, Updater-Helfer."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import deals  # noqa: E402
import perf  # noqa: E402
import scanners  # noqa: E402
import updater  # noqa: E402


def test_vdf():
    d = scanners.parse_vdf('"AppState"\n{\n"appid" "730"\n"name" "Counter-Strike 2"\n"Sub" { "x" "1" }\n}')
    assert d["appstate"]["appid"] == "730" and d["appstate"]["sub"]["x"] == "1"


def test_steam_rows():
    row = ('<a href="https://store.steampowered.com/app/1/x/" data-ds-appid="1" data-ds-tagids="[19,122]" '
           'class="search_result_row"><span class="title">Game</span><span class="search_review_summary positive" '
           'data-tooltip-html="Very Positive&lt;br&gt;91% of the 5,000 user reviews"></span>'
           '<div data-price-final="999" data-discount="50"><div class="discount_original_price">19,99€</div></div></a>')
    g = deals.parse_steam_rows(row, "EUR")[0]
    assert g["offers"][0]["price"] == 9.99 and g["offers"][0]["regular"] == 19.99
    assert g["rating"]["pct"] == 91 and {"action", "rpg"} <= g["tags"]


def test_merge_and_filters():
    a = {"title": "Game", "images": [], "tags": {"rpg"}, "ids": {"steam": "1"},
         "offers": [deals.offer("Steam", 10.0, 20.0, 50, "u", "EUR", "steam")]}
    b = {"title": "Game™", "images": [], "tags": set(), "ids": {"gog": "2"},
         "offers": [deals.offer("GOG", 8.0, 20.0, 60, "u", "EUR", "gog")]}
    e = deals.merge([[a], [b]])[0]
    assert deals.best_offer(e["offers"])["shop"] == "GOG"
    assert deals.matches(e, deals.Deals.normalize_filters({"price": "10", "tags": ["rpg"]}))
    assert not deals.matches(e, deals.Deals.normalize_filters({"price": "5"}))


def test_perf_models():
    assert perf.gpu_score("NVIDIA GeForce RTX 3060 Ti") == 115
    assert perf.cpu_score("Intel(R) Core(TM) i7-8700K CPU @ 3.70GHz") == 130
    assert perf.gpu_score("Intel(R) UHD Graphics 630") == 6
    req = perf.parse_requirements("<li><strong>Graphics:</strong> GTX 970 or RX 470</li><li><strong>Memory:</strong> 8 GB RAM</li>")
    assert req["gpu_score"] == 40 and req["ram_gb"] == 8


def test_changelog_and_versions():
    text = "## 2.0.0\n- a\n- b\n\n## 1.0.0\n- c\n"
    assert updater.parse_changelog(text, "1.0.0") == [("2.0.0", ["a", "b"])]
    assert updater.parse_version("v1.10.2") > updater.parse_version("1.9.9")
    assert updater.normalize_repo("https://github.com/a/b.git") == "a/b"


def test_owned_profile_parsing():
    import owned
    assert owned.parse_profile("https://steamcommunity.com/id/glegnartv/") == ("vanity", "glegnartv")
    assert owned.parse_profile("https://steamcommunity.com/profiles/76561198000000000") == ("id64", "76561198000000000")
    assert owned.parse_profile("76561198000000000") == ("id64", "76561198000000000")
    assert owned.parse_profile("glegnartv") == ("vanity", "glegnartv")
    assert owned.parse_profile("") is None


def test_owned_epic_catcache(tmp_path, monkeypatch):
    import base64
    import json
    import owned
    items = [
        {"id": "c1", "namespace": "ns1", "title": "Spiel A", "categories": [{"path": "games"}, {"path": "applications"}],
         "releaseInfo": [{"appId": "AppA", "platform": ["Windows"]}], "keyImages": []},
        {"id": "c2", "namespace": "ns1", "title": "DLC", "categories": [{"path": "addons"}], "mainGameItem": {"id": "c1"},
         "releaseInfo": [{"appId": "AppDLC", "platform": ["Windows"]}]},
    ]
    d = tmp_path / "Epic" / "EpicGamesLauncher" / "Data" / "Catalog"
    d.mkdir(parents=True)
    (d / "catcache.bin").write_bytes(base64.b64encode(json.dumps(items).encode()))
    monkeypatch.setenv("PROGRAMDATA", str(tmp_path))
    res = owned.epic_owned()
    assert [g["id"] for g in res] == ["epic:AppA"]
    assert res[0]["installed"] is False and "action=install" in res[0]["launch"]["target"]
