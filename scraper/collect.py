import hashlib,json,os,re,xml.etree.ElementTree as ET
from datetime import datetime,timezone
from email.utils import parsedate_to_datetime
import requests
ROOT=os.path.dirname(__file__)
CATS={"Music & nightlife","Food & markets","Art & culture","Technology","Sports","Outdoor activities","Free events","Workshops & meetups"}
def local(tag):return tag.rsplit("}",1)[-1].lower()
def child(node,names):
 for c in list(node):
  if local(c.tag) in names and c.text:return re.sub(r"\\s+"," ",c.text).strip()
 return ""
def date(s):
 if not s:return None
 try:d=datetime.fromisoformat(s.replace("Z","+00:00"))
 except ValueError:
  try:d=parsedate_to_datetime(s)
  except (TypeError,ValueError):return None
 if d.tzinfo is None:d=d.replace(tzinfo=timezone.utc)
 return d.astimezone(timezone.utc).isoformat()
def parse(src):
 r=requests.get(src["url"],timeout=30,headers={"User-Agent":"MunichEvents/1.0 event feed reader"});r.raise_for_status();root=ET.fromstring(r.content);rows=[]
 for item in (n for n in root.iter() if local(n.tag) in {"item","entry"}):
  title=child(item,{"title"});link=child(item,{"link"})
  if not link:
   for c in list(item):
    if local(c.tag)=="link":link=c.attrib.get("href","");break
  if not title or not link:continue
  uid=child(item,{"guid","id"}) or link;cat=src.get("category","Art & culture")
  rows.append({"source_id":src["id"],"source_name":src["name"],"source_event_id":hashlib.sha256(uid.encode()).hexdigest()[:40],"title":title,"description":child(item,{"description","summary","content"})[:5000] or None,"category":cat if cat in CATS else "Art & culture","city":src.get("city","Munich"),"starts_at":date(child(item,{"pubdate","published","updated","date"})),"url":link,"is_free":cat=="Free events","status":"active","last_seen_at":datetime.now(timezone.utc).isoformat()})
 return rows
def main():
 base=os.environ["SUPABASE_URL"].rstrip("/");key=os.environ["SUPABASE_SERVICE_ROLE_KEY"]
 with open(os.path.join(ROOT,"sources.json"),encoding="utf-8") as f:sources=json.load(f).get("sources",[])
 h={"apikey":key,"Authorization":f"Bearer {key}","Content-Type":"application/json","Prefer":"resolution=merge-duplicates"};total=0
 for src in sources:
  if not src.get("enabled") or src.get("type")!="rss":continue
  try:
   rows=parse(src)
   if not rows:print("No entries parsed:",src["name"]);continue
   res=requests.post(f"{base}/rest/v1/events?on_conflict=source_id,source_event_id",headers=h,json=rows,timeout=45);res.raise_for_status();total+=len(rows);print("Upserted",len(rows),"from",src["name"])
  except Exception as exc:print("Source failed",src.get("name"),exc)
 print("Total upserted:",total)
if __name__=="__main__":main()