"""Daily primary-source research, deterministic ranking and safe educational story selection.
No invented live prices, no claims of virality without measured signals."""
import datetime as dt, json, re, xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import urlparse
import requests
UTC=dt.timezone.utc
FEEDS={
 "Federal Reserve":("https://www.federalreserve.gov/feeds/press_monetary.xml",{"www.federalreserve.gov","federalreserve.gov"}),
 "ECB":("https://www.ecb.europa.eu/rss/press.html",{"www.ecb.europa.eu","ecb.europa.eu"}),
 "BLS":("https://www.bls.gov/feed/bls_latest.rss",{"www.bls.gov","bls.gov"}),
 "SEC":("https://www.sec.gov/news/pressreleases.rss",{"www.sec.gov","sec.gov"}),
 "EIA":("https://www.eia.gov/rss/press_rss.xml",{"www.eia.gov","eia.gov"})}
TOPICS=[
 ("rates",r"\b(interest rates?|monetary policy|federal funds|policy rate|deposit facility)\b",18),
 ("inflation",r"\b(inflation|consumer price|cpi|producer price)\b",6),
 ("oil",r"\b(oil|petroleum|crude|energy outlook)\b",13),
 ("jobs",r"\b(employment|payroll|unemployment|labor market)\b",14),
 ("risk",r"\b(fraud|investor alert|investment scam|securities fraud)\b",27)]
HEADERS={"User-Agent":"BiSaStickVerse educational research/1.0 (public RSS reader)","Accept":"application/rss+xml, application/xml, text/xml, text/html"}
def fetch(url):
    r=requests.get(url,headers=HEADERS,timeout=(5,12),allow_redirects=True)
    r.raise_for_status()
    if len(r.content)>5_000_000: raise ValueError("oversized feed")
    return r
def date(value):
    try: d=parsedate_to_datetime(value)
    except (ValueError,TypeError,OverflowError): d=dt.datetime.fromisoformat(value.replace("Z","+00:00"))
    return d.replace(tzinfo=d.tzinfo or UTC).astimezone(UTC)
def clean(x): return " ".join(re.sub(r"<[^>]+>"," ",x or "").split())
def research(now=None,analytics=None):
    now=now or dt.datetime.now(UTC); candidates=[]; failures=[]
    for source,(url,hosts) in FEEDS.items():
        try:
            response=fetch(url)
            if urlparse(response.url).hostname not in hosts: raise ValueError("unexpected feed host")
            root=ET.fromstring(response.content)
            for item in root.findall(".//item")[:25]:
                try:
                    title=clean(item.findtext("title")); link=clean(item.findtext("link")); stamp=date(item.findtext("pubDate") or "")
                    age=(now-stamp).total_seconds()/3600
                    if not 0<=age<=96 or urlparse(link).scheme!="https" or urlparse(link).hostname not in hosts: continue
                    for topic,pattern,day in TOPICS:
                        if not re.search(pattern,title,re.I): continue
                        # Verify the official linked page is reachable and stays on source domain.
                        article=fetch(link)
                        if urlparse(article.url).hostname not in hosts: continue
                        freshness=max(0,1-age/96)
                        candidates.append({"topic":topic,"day":day,"source":source,"title":title,"url":link,"published":stamp.isoformat(),"age_hours":round(age,2),"freshness":round(freshness,4)})
                        break
                except (requests.RequestException,ValueError,TypeError,OverflowError): continue
        except (requests.RequestException,ET.ParseError,ValueError): failures.append(source)
    for c in candidates:
        peers={v["source"] for v in candidates if v["topic"]==c["topic"]}
        # Corroboration is thematic, not verification of identical claims.
        # No popularity or audience score without measured data.
        a=(analytics or {}).get(c["topic"])
        c["audience_signal"]=a if isinstance(a,(float,int)) and 0<=a<=1 else None
        c["score"]=round(50*c["freshness"]+25+min(15,5*len(peers))+10*(c["audience_signal"] or 0),2)
    candidates.sort(key=lambda c:(-c["score"],c["url"]))
    return {"checked_at":now.isoformat(),"candidates":candidates,"unavailable_sources":failures,
            "popularity_verified":False,"audience_data_available":bool(analytics)}
HOOKS={
 "rates":"Could one interest rate announcement change the way you think about borrowing?",
 "inflation":"Why can the same grocery budget suddenly buy less?",
 "oil":"What makes an oil headline matter to your everyday budget?",
 "jobs":"What can an employment report tell us, and what can it not tell us?",
 "risk":"Could a convincing investment pitch be hiding a serious warning sign?"}
def choose(slot,stories,report,used_urls=()):
    # 21 of 30 slots are eligible for current-event topics; 9 are reserved evergreen.
    dynamic=slot%10 not in (4,7,0)
    choices=[c for c in report["candidates"] if c["url"] not in used_urls]
    c=choices[0] if dynamic and choices else None
    s=json.loads(json.dumps(stories[(c["day"] if c else slot)-1]))
    s["slot"]=slot
    s["content_mode"]="news_linked_education" if c else "evergreen_fallback" if dynamic else "evergreen"
    if c:
        s["source"]=c
        # Use a narrowly truthful source reference, not unverified numbers or a copied article.
        lead={"rates":"Bipin checks a recent monetary policy announcement.",
              "inflation":"Sana checks a recent official price report.",
              "oil":"Bipin checks a recent official energy update.",
              "jobs":"Sana checks a recent official employment update.",
              "risk":"Bipin checks a recent official financial enforcement update."}[c["topic"]]
        s["beats"][0]=HOOKS[c["topic"]]+" "+lead
        if c["topic"]=="jobs":
            s["title"]="What jobs reports can tell us"
            s["beats"][1]="Employment reports describe hiring and unemployment. One report cannot tell you whether every household or business is doing well."
            s["beats"][2]="Bipin compares the reporting period, previous releases and revisions. For your own budget, a savings buffer can help when income changes unexpectedly."
            s["beats"][3]="Look at the evidence before jumping to conclusions. Learn smarter. Think bigger."
            s["cards"]=["EMPLOYMENT REPORT","CHECK THE PERIOD","REVISIONS MATTER"]
        s["source_label"]=c["source"]+" | "+c["published"][:10]
    return s
