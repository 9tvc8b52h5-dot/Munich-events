import hashlib,json,os,re,xml.etree.ElementTree as ET
from datetime import datetime,timezone
import requests
ROOT=os.path.dirname(__file__)
OUT=os.path.join(ROOT,"..","public","events.json")
CATS={"Music & nightlife","Food & markets","Art & culture","Technology","Sports","Outdoor activities","Free events","Workshops & meetups"}
def local(tag): return tag.rsplit("}",1)[-1].lower()
def text(node,names):
 for c in node.iter():
  if local(c.tag) in names and c.text and c.text.strip(): return re.sub(r"\\s+"," ",c.text).strip()
 return ""
def parse_date(s):
 if not s:return None
 try:
  d=datetime.fromisoformat(s.replace("Z","+00:00"))
  if d.tzinfo is None:d=d.replace(tzinfo=timezone.utc)
  return d.astimezone(timezone.utc).isoformat()
 except ValueError:return None
def parse(src):
 response=requests.get(src["url"],timeout=30,headers={"User-Agent":"MunichEvents/1.0 (+event feed reader)"})
 response.raise_for_status()
 root=ET.fromstring(response.content);rows=[]
 for item in (n for n in root.iter() if local(n.tag) in {"item","entry"}):
  title=text(item,{"title"});link=text(item,{"link"})
  if not link:
   for c in list(item):
    if local(c.tag)=="link":link=c.attrib.get("href","");break
  if not title or not link:continue
  uid=text(item,{"guid","id"}) or link
  # Only use fields explicitly intended as event start dates; never mistake an article's publication date for an event date.
  starts=text(item,{"startdate","eventstart","eventstartdate","dtstart","x-start-date"})
  category=src.get("category","Art & culture")
  rows.append({"id":hashlib.sha256((src["id"]+"|"+uid).encode()).hexdigest()[:24],"title":title,"description":text(item,{"description","summary"})[:3000] or None,"category":category if category in CATS else "Art & culture","venue":text(item,{"venue","location"}) or None,"city":src.get("city","Munich"),"starts_at":parse_date(starts),"url":link,"source_name":src["name"]})
 return rows
def main():
 with open(os.path.join(ROOT,"sources.json"),encoding="utf-8") as f:sources=json.load(f).get("sources",[])
 events=[];seen=set()
 for src in sources:
  if not src.get("enabled") or src.get("type")!="rss":continue
  try:
   rows=parse(src)
   for row in rows:
    if row["id"] not in seen:events.append(row);seen.add(row["id"])
   print("Read",len(rows),"entries from",src["name"])
  except Exception as exc:print("Source failed:",src.get("name"),str(exc))
 events.sort(key=lambda e:(e["starts_at"] is None,e["starts_at"] or "",e["title"].lower()))
 os.makedirs(os.path.dirname(OUT),exist_ok=True)
 with open(OUT,"w",encoding="utf-8") as f:json.dump(events,f,ensure_ascii=False,indent=2)
 print("Wrote",len(events),"events to",OUT)
if __name__=="__main__":main()
