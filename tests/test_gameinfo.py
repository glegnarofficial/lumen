import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import gameinfo  # noqa: E402

XML = """<?xml version="1.0" encoding="UTF-8"?><playerstats><game><gameName>Portal 2</gameName></game>
<achievements>
<achievement closed="1"><iconClosed><![CDATA[https://x/a.jpg]]></iconClosed><iconOpen><![CDATA[https://x/a_g.jpg]]></iconOpen>
<name><![CDATA[Wake Up Call]]></name><apiname><![CDATA[ACH.WAKE]]></apiname><description><![CDATA[Survive &amp; win]]></description>
<unlockTimestamp>1700000000</unlockTimestamp></achievement>
<achievement closed="0"><iconClosed><![CDATA[https://x/b.jpg]]></iconClosed><iconOpen><![CDATA[https://x/b_g.jpg]]></iconOpen>
<name><![CDATA[Lunar]]></name><apiname><![CDATA[ACH.MOON]]></apiname><description><![CDATA[Shoot the moon]]></description></achievement>
<achievement closed="1"><iconClosed>https://x/c.jpg</iconClosed><name>Old</name><apiname>ACH.OLD</apiname><description>d</description>
<unlockTimestamp>1600000000</unlockTimestamp></achievement>
</achievements></playerstats>"""


def test_xml_and_summary():
    items = gameinfo.parse_achievements_xml(XML)
    assert len(items) == 3
    assert items[0]["unlocked"] and items[0]["desc"] == "Survive & win" and items[0]["icon"] == "https://x/a.jpg"
    assert not items[1]["unlocked"] and items[1]["icon"] == "https://x/b_g.jpg"
    for a, p in zip(items, (40.0, 3.0, 12.5)):
        a["pct"] = p
    s = gameinfo.summarize(items, source="profil")
    assert (s["achieved"], s["total"], s["pct"]) == (2, 3, 67)
    assert s["recent"][0]["name"] == "Wake Up Call"
    assert s["rarest"]["name"] == "Old"
    assert s["next"][0]["name"] == "Lunar"


def test_xml_private():
    try:
        gameinfo.parse_achievements_xml("<response><error><![CDATA[This profile is private.]]></error></response>")
    except gameinfo.InfoError as exc:
        assert "öffentlich" in str(exc)
    else:
        raise AssertionError


def test_librarycache():
    ach = {"vecHighlight": [{"strID": "A1", "strName": "Erster", "strDescription": "x", "bAchieved": True,
                             "rtUnlocked": 1700000000, "strImage": "abc.jpg", "flAchieved": 55.25}],
           "vecUnachieved": [{"strID": "A2", "strName": "Zweiter", "bAchieved": False, "strImage": "def.jpg", "flAchieved": 20}],
           "nAchieved": 7, "nTotal": 30}
    raw = [["friends", {"version": 1, "data": {}}], ["achievements", {"version": 2, "data": json.dumps(ach)}]]
    res = gameinfo.parse_librarycache_achievements(raw, "620")
    assert (res["achieved"], res["total"]) == (7, 30)
    assert res["items"][0]["icon"].endswith("/apps/620/abc.jpg") and res["items"][0]["pct"] == 55.2
    s = gameinfo.summarize(res["items"], res["achieved"], res["total"], "client")
    assert s["pct"] == 23 and s["next"][0]["name"] == "Zweiter" and not s["all"]
    assert gameinfo.parse_librarycache_achievements([["achievements", {"data": {"nTotal": 0}}]], "1") is None


def test_account_ids():
    assert gameinfo.account_ids(["76561197960287930", "x"]) == ["22202"]


def test_hltb_candidates():
    js = ('a=fetch("/api/search/".concat("4b4cbe").concat("570602c88660f7"),{method:"POST",body:x});'
          'b=fetch("/api/user/abc",{method:"POST"});c=fetch("/api/seek/d3adb33f",{headers:{},method:"POST"});'
          'd=await fetch(`/api/search/site/init?t=${Date.now()}`);r=await fetch("/api/search/site",{method:"POST",headers:{}})')
    c = gameinfo.hltb_candidates(js)
    assert c[0] == "search/site"
    assert "search/4b4cbe570602c88660f7" in c and "seek/d3adb33f" in c
    assert all(not p.startswith("user") for p in c)


def test_hltb_pick():
    rows = [{"game_name": "Portal", "comp_main": 10000}, {"game_name": "Portal 2", "game_id": 7231, "comp_main": 30600,
            "comp_plus": 50000, "comp_100": 79200, "game_image": "Portal_2.jpg"}, {"game_name": "Portal 2: Lab", "comp_main": 1}]
    r = gameinfo.hltb_public(gameinfo.hltb_pick("Portal 2", rows))
    assert r["main"] == 8.5 and r["complete"] == 22.0 and r["url"].endswith("/game/7231")
    assert r["image"] == "https://howlongtobeat.com/games/Portal_2.jpg"
    assert gameinfo.hltb_pick("Baldur's Gate 3", [{"game_name": "Baldur's Gate 3", "comp_main": 1}])
    assert gameinfo.hltb_pick("Völlig anderes Spiel", rows) is None
