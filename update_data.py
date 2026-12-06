#!/usr/bin/env python3
"""Erzeugt data/data.json aus den verlinkten Spielplanquellen."""
import json, os, re, sys
from datetime import datetime, date
from pathlib import Path
from urllib.parse import urlencode
import requests
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "data" / "data.json"
TODAY = date.today()
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; FussballTermineDashboard/1.0)"}
API = os.getenv("FUSSBALL_API_BASE", "https://pkpihpskwtxmxs25d33hbambia0ayuup.lambda-url.eu-central-1.on.aws").rstrip("/")

CLUBS = [
    ("SG Orlen 1 (B-Junioren)", "011MIB1K74000000VTVG0001VTR8C1K7", "https://www.fussball.de/mannschaft/sg-orlen-1-sg-orlen-hessen/-/saison/2627/team-id/011MIB1K74000000VTVG0001VTR8C1K7#!/"),
    ("SV Wiesbaden 1899", "011MIA3SL4000000VTVG0001VTR8C1K7", "https://www.fussball.de/mannschaft/sv-wiesbaden-1899-sv-wiesbaden-hessen/-/saison/2627/team-id/011MIA3SL4000000VTVG0001VTR8C1K7#!/"),
    ("Kickers Offenbach", "011MIDUI2S000000VTVG0001VTR8C1K7", "https://www.fussball.de/mannschaft/kickers-offenbach-kickers-offenbach-hessen/-/saison/2627/team-id/011MIDUI2S000000VTVG0001VTR8C1K7#!/"),
    ("FC Eddersheim", "011MIA9IU8000000VTVG0001VTR8C1K7", "https://www.fussball.de/mannschaft/fc-eddersheim-fc-eddersheim-hessen/-/saison/2627/team-id/011MIA9IU8000000VTVG0001VTR8C1K7#!/"),
    ("FV Biebrich 02", "011MIEFU3K000000VTVG0001VTR8C1K7", "https://www.fussball.de/mannschaft/fv-biebrich-02-fv-biebrich-hessen/-/saison/2627/team-id/011MIEFU3K000000VTVG0001VTR8C1K7#!/"),
]
DFB = [
    ("U 21", "https://www.dfb.de/maenner/nationalmannschaften/u-21/spiele-und-termine"),
    ("U 20", "https://www.dfb.de/maenner/nationalmannschaften/u-20/spiele-und-termine"),
    ("U 19", "https://www.dfb.de/maenner/nationalmannschaften/u-19/spiele-und-termine"),
    ("U 18", "https://www.dfb.de/maenner/nationalmannschaften/u-18/spiele-und-termine"),
    ("U 17", "https://www.dfb.de/maenner/nationalmannschaften/u-17/spiele-und-termine"),
]

def get_json(url):
    r = requests.get(url, headers=HEADERS, timeout=35)
    r.raise_for_status()
    return r.json()

def parse_team_payload(payload):
    if isinstance(payload, dict):
        inner = payload.get("data", payload)
        if isinstance(inner, dict):
            payload = inner.get("matches", [])
        elif isinstance(inner, list):
            payload = inner
        else:
            payload = []
    if not isinstance(payload, list):
        raise ValueError("Unerwartetes Antwortformat der Spielplan-API")
    result=[]
    for g in payload:
        ko = g.get("kickOff") or g.get("kickoff") or g.get("dateTime") or ""
        if not ko: continue
        d = ko[:10]
        if d < TODAY.isoformat(): continue
        home = g.get("homeSide") or g.get("home") or {}
        away = g.get("awaySide") or g.get("away") or {}
        if isinstance(home, str): home={"name":home}
        if isinstance(away, str): away={"name":away}
        result.append({
            "date": d, "time": ko[11:16] if len(ko)>=16 else "",
            "home": home.get("name",""), "away": away.get("name",""),
            "title": f'{home.get("name","")} – {away.get("name","")}'.strip(" –"),
            "competition": g.get("league") or g.get("competition") or g.get("squad") or "",
            "venue": g.get("address") or g.get("venue") or g.get("location") or "",
            "url": g.get("link") or g.get("url") or ""
        })
    return sorted(result,key=lambda x:(x["date"],x["time"]))

def get_club_matches(team_id):
    start = TODAY.strftime("%d.%m.%Y")
    end = date(TODAY.year+1, 6, 30).strftime("%d.%m.%Y")
    url=f"{API}/games/team/{team_id}?{urlencode({'start':start,'end':end})}"
    return parse_team_payload(get_json(url))

def parse_date(text):
    """Erkennt DFB-Terminangaben dd.mm.yyyy und Datumsbereiche dd.-dd.mm.yyyy."""
    s = re.sub(r"\s+", " ", text.replace("\xa0"," ")).strip()
    m = re.search(r"(\d{1,2})\s*[.–-]\s*(\d{1,2})\.\s*(\d{1,2})\.\s*(\d{4})",s)
    if m:
        day, day2, month, year = map(int,m.groups())
        try:return date(year,month,day)
        except ValueError:return None
    m = re.search(r"(\d{1,2})\.\s*(\d{1,2})\.\s*(\d{4})",s)
    if m:
        day,month,year=map(int,m.groups())
        try:return date(year,month,day)
        except ValueError:return None
    return None

def parse_dfb(url):
    r=requests.get(url,headers=HEADERS,timeout=35); r.raise_for_status()
    soup=BeautifulSoup(r.text,"html.parser")
    table=soup.find("table")
    if not table: raise ValueError("Keine Termin-Tabelle gefunden")
    rows=[]
    for tr in table.find_all("tr"):
        cells=[c.get_text(" ",strip=True) for c in tr.find_all(["td","th"])]
        if len(cells)<3 or cells[0].lower().startswith("datum"): continue
        d=parse_date(cells[0])
        if not d or d<TODAY: continue
        time=cells[1] if len(cells)>1 else ""
        event=cells[2] if len(cells)>2 else "Termin"
        venue=cells[3] if len(cells)>3 else ""
        if time in ("", "–", "-"): time=""
        rows.append({"date":d.isoformat(),"time":time,"title":event,"competition":"DFB-Termin","venue":venue or "","home":"","away":""})
    return sorted(rows,key=lambda x:(x["date"],x["time"]))

def main():
    # Letzten erfolgreichen Stand pro Team behalten, falls eine Quelle vorübergehend ausfällt.
    try:
        previous=json.loads(OUT.read_text(encoding="utf-8"))
    except Exception:
        previous={}
    old_teams={x.get("name"):x for x in previous.get("teams",[])}
    old_dfb={x.get("name"):x for x in previous.get("dfb",[])}
    teams=[]
    for name,tid,link in CLUBS:
        item={"name":name,"team_id":tid,"source":link,"matches":[]}
        try:item["matches"]=get_club_matches(tid)
        except Exception as e:
            item["matches"]=old_teams.get(name,{}).get("matches",[])
            item["error"]=f"{type(e).__name__}: {e}"
            print(f"[WARN] {name}: {item['error']}",file=sys.stderr)
        teams.append(item)
    dfb=[]
    for name,url in DFB:
        item={"name":name,"source":url,"matches":[]}
        try:item["matches"]=parse_dfb(url)
        except Exception as e:
            item["matches"]=old_dfb.get(name,{}).get("matches",[])
            item["error"]=f"{type(e).__name__}: {e}"
            print(f"[WARN] DFB {name}: {item['error']}",file=sys.stderr)
        dfb.append(item)
    data={"updated_at":datetime.now().astimezone().isoformat(timespec="seconds"),"teams":teams,"dfb":dfb}
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding="utf-8")
    print(f"Geschrieben: {OUT}")

if __name__=="__main__": main()
