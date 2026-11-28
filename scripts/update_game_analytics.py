#!/usr/bin/env python3
"""Build static, server-collected public analytics snapshots for charted Roblox games."""
import json, os, time, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

CHARTS = Path("data/market-intelligence.json")
OUT = Path("data/game-analytics")
HEADERS = {"User-Agent":"Mozilla/5.0 (compatible; RobloxMarketIntelligence/1.0)", "Accept":"application/json"}
BASE = "https://apis.roblox.com/game-passes/v1/universes/{}/game-passes?passView=Full&pageSize=100"

def get_json(url, timeout=30):
    req=urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))

def query_average_session(uid, api_key):
    end=datetime.now(timezone.utc).replace(hour=0,minute=0,second=0,microsecond=0)
    start=end-timedelta(days=30)
    body={"metric":"AverageSessionLengthMinutes","granularity":"OneDay",
          "startTime":start.isoformat().replace("+00:00","Z"),
          "endTime":end.isoformat().replace("+00:00","Z")}
    req=urllib.request.Request(
        f"https://apis.roblox.com/analytics-query-api/v1/universes/{uid}/metrics",
        data=json.dumps(body).encode("utf-8"),
        headers={**HEADERS,"Content-Type":"application/json","x-api-key":api_key},
        method="POST")
    with urllib.request.urlopen(req,timeout=30) as response:
        payload=json.loads(response.read().decode("utf-8"))
    if not payload.get("done",True):
        return None, "Roblox Analytics returned a long-running operation; polling is not yet implemented"
    points=[]
    for series in payload.get("response",{}).get("values",[]):
        points.extend(series.get("dataPoints",[]))
    points=[p for p in points if isinstance(p.get("value"),(int,float))]
    if not points:
        return None, "Roblox Analytics returned no average-session data for the last 30 days"
    latest=max(points,key=lambda p:p.get("time",""))
    return {"value":latest["value"],"time":latest.get("time"),"unit":"minutes","metric":"AverageSessionLengthMinutes"}, None

def main():
    if not CHARTS.exists():
        raise SystemExit("Market chart snapshot missing; run update_market_intelligence.py first.")
    market=json.loads(CHARTS.read_text(encoding="utf-8"))
    unique={}
    # Cover games appearing in global charts only; avoids collecting hundreds of country duplicates.
    for key in ("top-playing-now|all","most-popular|all","top-trending|all"):
        for game in market.get("charts",{}).get(key,{}).get("games",[]):
            uid=game.get("universe_id")
            if uid: unique[int(uid)]=game
    if not unique:
        raise SystemExit("No games found in global market charts.")
    OUT.mkdir(parents=True,exist_ok=True)
    ids=list(unique)
    metadata={}
    # Official Roblox game details support up to 50 universe IDs per request.
    for start in range(0,len(ids),50):
        batch=ids[start:start+50]
        url="https://games.roblox.com/v1/games?"+urllib.parse.urlencode({"universeIds":",".join(map(str,batch))})
        try:
            for item in get_json(url).get("data",[]): metadata[int(item["id"])]=item
        except Exception as e:
            print("Official metadata batch failed:",e)
    total=len(ids)
    analytics_key=os.environ.get('ROBLOX_ANALYTICS_API_KEY','').strip()
    for n,uid in enumerate(ids,1):
        chart=unique[uid]
        record={"schema_version":1,"universe_id":uid,"checked_at":datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00","Z"),
                "chart_entry":chart,"robloxGame":metadata.get(uid),"secondary":None,"passes":[],"errors":[]}
        if analytics_key:
            try:
                session, session_error=query_average_session(uid,analytics_key)
                if session:
                    record["average_session"]=session
                elif session_error:
                    record["errors"].append("Average session: "+session_error)
            except Exception as e:
                record["errors"].append("Average session: "+str(e))
        place=chart.get("root_place_id")
        if place:
            url="https://devstack.works/api/game/"+urllib.parse.quote(str(place))
            try: record["secondary"]=get_json(url)
            except Exception as e: record["errors"].append("DevStack: "+str(e))
            time.sleep(1.05)
        url=BASE.format(uid)
        try:
            payload=get_json(url)
            record["passes"]=payload.get("gamePasses") or payload.get("data") or []
            record["passes_response"]=payload
        except Exception as e:
            record["errors"].append("Game Passes: "+str(e))
        path=OUT/(str(uid)+".json")
        path.write_text(json.dumps(record,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        print(f"[{n}/{total}] {uid}: metadata={'yes' if record['robloxGame'] else 'no'}, passes={len(record['passes'])}, errors={len(record['errors'])}")
        time.sleep(0.25)
    index={"schema_version":1,"checked_at":datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00","Z"),
           "source":"Roblox public charts + official Games API + DevStack + public Game Pass endpoint + Roblox Analytics API when authorized",
           "game_count":total,"universe_ids":ids}
    (OUT/"index.json").write_text(json.dumps(index,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("Wrote analytics snapshots for",total,"games.")

if __name__=="__main__": main()
