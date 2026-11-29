#!/usr/bin/env python3
"""Collect Roblox's public discovery charts into a static hourly snapshot.

Roblox's Explore API is public but undocumented and may change. Failures are
stored per chart; stale values are never relabelled as freshly verified.
"""
import json, os, re, sys, time, urllib.parse, urllib.request
from datetime import datetime, timezone
from pathlib import Path

BASE = "https://apis.roblox.com/explore-api/v1"
OUT = Path("data/market-intelligence.json")
COUNTRIES = [
    ("US","United States"),("BR","Brazil"),("JP","Japan"),("KR","South Korea"),
    ("ID","Indonesia"),("PH","Philippines"),("GB","United Kingdom"),("CA","Canada"),
    ("AU","Australia"),("DE","Germany"),("FR","France"),("MX","Mexico"),
    ("TH","Thailand"),("VN","Vietnam"),("TR","Türkiye"),("IN","India"),
    ("SG","Singapore"),("MY","Malaysia"),("ES","Spain"),("PL","Poland"),
]
SORTS = {
    "top-playing-now": ("top-playing-now", "Top Playing Now"),
    "most-popular": ("most-popular", "Most Popular"),
    "top-trending": ("top-trending", "Top Trending"),
}
SESSION = "roblox-market-intelligence-hourly"
HEADERS = {"User-Agent":"Mozilla/5.0 (compatible; RobloxMarketIntelligence/1.0)", "Accept":"application/json"}

def get_json(url):
    req=urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=35) as r:
        return json.loads(r.read().decode("utf-8"))

def api_url(path, params):
    return BASE + path + "?" + urllib.parse.urlencode(params)

def norm_key(s):
    return re.sub(r"[^a-z0-9]", "", str(s).lower())

def deep_items(obj):
    if isinstance(obj, dict):
        yield obj
        for v in obj.values():
            yield from deep_items(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from deep_items(v)

def extract_games(payload):
    candidates=[]
    seen=set()
    for item in deep_items(payload):
        uid=(item.get("universeId") or item.get("universe_id") or item.get("gameId") or item.get("contentId"))
        if uid is None: continue
        try: uid=int(uid)
        except (ValueError,TypeError): continue
        if uid<=0 or uid in seen: continue
        # Do not mistake place IDs for universe IDs unless Roblox explicitly labels them as contentId.
        name=item.get("name") or item.get("title") or item.get("displayName") or ""
        players=item.get("playerCount", item.get("playing", item.get("playingNow", item.get("concurrentUsers", item.get("totalPlaying", 0)))))
        try: players=int(players or 0)
        except (ValueError,TypeError): players=0
        seen.add(uid)
        # Preserve genre fields if the Explore response already includes them.
        candidates.append({"universe_id":uid,"name":str(name),"playing":players,
                           "root_place_id":item.get("rootPlaceId") or item.get("root_place_id") or item.get("placeId"),
                           "creator":item.get("creatorName") or item.get("creator") or "",
                           "genre":item.get("genre") or "",
                           "genre_l1":item.get("genre_l1") or item.get("genreL1") or "",
                           "genre_l2":item.get("genre_l2") or item.get("genreL2") or ""})
    return candidates[:100]

def enrich(games):
    if not games: return games
    ids=[str(g["universe_id"]) for g in games]
    meta={}
    for start in range(0,len(ids),50):
        try:
            payload=get_json("https://games.roblox.com/v1/games?"+urllib.parse.urlencode({"universeIds":",".join(ids[start:start+50])}))
            for x in payload.get("data",[]): meta[int(x["id"])]=x
        except Exception as e:
            print("Metadata enrichment warning:",e,file=sys.stderr)
    for g in games:
        m=meta.get(g["universe_id"],{})
        g["name"]=m.get("name") or g["name"] or "Unknown experience"
        creator=m.get("creator") or {}
        g["creator"]=creator.get("name") or (g["creator"] if isinstance(g["creator"],str) else "")
        g["playing"]=m.get("playing",g["playing"])
        g["root_place_id"]=m.get("rootPlaceId") or g.get("root_place_id")
        g["visits"]=m.get("visits")
        # Prefer current taxonomy, but do not erase fields from Explore when
        # the separate metadata endpoint omits them.
        g["genre"]=m.get("genre") or g.get("genre") or ""
        g["genre_l1"]=m.get("genre_l1") or m.get("genreL1") or g.get("genre_l1") or ""
        g["genre_l2"]=m.get("genre_l2") or m.get("genreL2") or g.get("genre_l2") or ""
    # Fetch icons in a single batched request.
    try:
        q=urllib.parse.urlencode({"universeIds":",".join(ids[:100]),"size":"150x150","format":"Png","isCircular":"false"})
        thumbs=get_json("https://thumbnails.roblox.com/v1/games/icons?"+q).get("data",[])
        icons={int(x["targetId"]):x.get("imageUrl") for x in thumbs if x.get("imageUrl")}
        for g in games: g["icon_url"]=icons.get(g["universe_id"])
    except Exception as e: print("Thumbnail warning:",e,file=sys.stderr)
    return games

def fetch_chart(sort_id,country):
    params={"sessionId":SESSION,"sortId":sort_id,"device":"computer","country":country}
    payload=get_json(api_url("/get-sort-content",params))
    games=extract_games(payload)
    if not games:
        raise RuntimeError("Roblox returned no recognizable game entries for sort "+sort_id)
    games=enrich(games)[:100]
    return games

def main():
    now=datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00","Z")
    old={}
    if OUT.exists():
        try: old=json.loads(OUT.read_text(encoding="utf-8"))
        except Exception: old={}
    oldcharts=old.get("charts",{})
    charts={}
    countries=[{"code":c,"name":n} for c,n in COUNTRIES]
    targets=[("top-playing-now","all")]
    for c,_ in COUNTRIES:
        targets.extend([("most-popular",c),("top-trending",c)])
    # Also collect global variants for all three metrics.
    targets.extend([("most-popular","all"),("top-trending","all")])
    failures=0
    for sort_key,country in targets:
        sort_id,_=SORTS[sort_key]
        key=sort_key+"|"+country
        try:
            games=fetch_chart(sort_id,country)
            previous=oldcharts.get(key,{})
            oldranks={str(g.get("universe_id")):i+1 for i,g in enumerate(previous.get("games",[]))}
            for i,g in enumerate(games,1):
                oldrank=oldranks.get(str(g["universe_id"]))
                g["rank_change"]=(oldrank-i) if oldrank is not None else None
                g["rank"]=i
            note="Top Playing Now is a global chart and is the same regardless of selected country." if sort_key=="top-playing-now" else ""
            charts[key]={"status":"ok","checked_at":now,"games":games,"note":note}
            print("OK",key,len(games))
        except Exception as e:
            failures+=1
            prior=oldcharts.get(key,{})
            # Preserve the last successful snapshot, but retain the failed check timestamp separately.
            if prior.get("status")=="ok":
                charts[key]={**prior,"status":"stale","last_attempt_at":now,"error":str(e)}
            else:
                charts[key]={"status":"error","checked_at":now,"games":[],"error":str(e)}
            print("FAILED",key,str(e),file=sys.stderr)
        time.sleep(0.25)
    result={"schema_version":1,"status":"ok" if failures==0 else "partial","checked_at":now,
            "source":"Roblox public Explore Charts API","source_url":"https://www.roblox.com/charts",
            "countries":countries,"charts":charts,
            "message":(str(failures)+" chart requests failed; cached data retained where available." if failures else "All configured charts refreshed successfully."),
            "failed_charts":failures}
    OUT.parent.mkdir(parents=True,exist_ok=True)
    OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("Wrote",OUT,"with",len(charts),"chart slots and",failures,"failures")
    # Don't fail the workflow for a small number of optional country failures.
    if failures==len(targets): raise SystemExit("All chart requests failed; no usable source response.")

if __name__=="__main__": main()
