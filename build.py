import re,html,json,datetime,requests,feedparser
FEEDS=[("BBC","https://feeds.bbci.co.uk/news/world/africa/rss.xml"),
("BBC","https://feeds.bbci.co.uk/news/world/asia/rss.xml"),
("BBC","https://feeds.bbci.co.uk/news/world/europe/rss.xml"),
("BBC","https://feeds.bbci.co.uk/news/world/latin_america/rss.xml"),
("BBC","https://feeds.bbci.co.uk/news/world/middle_east/rss.xml"),
("BBC","https://feeds.bbci.co.uk/news/world/rss.xml"),("BBC","https://feeds.bbci.co.uk/news/business/rss.xml"),
("NYT","https://rss.nytimes.com/services/xml/rss/nyt/Politics.xml"),("NPR","https://feeds.npr.org/1001/rss.xml"),
("Fox News","https://moxie.foxnews.com/google-publisher/politics.xml"),("The Guardian","https://www.theguardian.com/fashion/rss"),
("NYT","https://rss.nytimes.com/services/xml/rss/nyt/SmallBusiness.xml"),
("TechCrunch","https://techcrunch.com/category/startups/feed/"),("Marketing Dive","https://www.marketingdive.com/feeds/news/")]
raw=[]
for name,url in FEEDS:
    try:
        r=requests.get(url,timeout=20,headers={"User-Agent":"NewsWrapped/1.0"});r.raise_for_status()
        for e in feedparser.parse(r.content).entries[:25]:
            t=e.get("published_parsed")
            raw.append((name,url,e.title,e.get("summary",""),e.link,"%04d-%02d-%02d"%tuple(t[:3]) if t else datetime.date.today().isoformat()))
    except Exception as x: print("skipped",url,x)
PLACES={k:v for g in json.loads(r'''{"Americas": {"United States": "\\bU\\.?S\\.?\\b|America", "Canada": "Canad", "Mexico": "Mexic", "Brazil": "Brazil", "Argentina": "Argentin", "Cuba": "\\bCuba", "Venezuela": "Venezuel", "Colombia": "Colombia"}, "Europe": {"United Kingdom": "\\bUK\\b|Britain|British", "France": "France|French", "Germany": "German", "Italy": "Italy|Italian", "Spain": "Spain|Spanish", "Poland": "Poland|Polish", "Ukraine": "Ukrain", "Russia": "Russia"}, "Asia and Pacific": {"China": "China|Chinese", "Japan": "Japan", "South Korea": "South Korea", "India": "\\bIndia\\b|\\bIndian\\b", "Pakistan": "Pakistan", "Bangladesh": "Bangladesh", "Indonesia": "Indonesia", "Philippines": "Philippin|Filipino", "Australia": "Australia"}, "Middle East": {"Israel": "Israel", "Gaza and West Bank": "Gaza|Palestin|West Bank", "Iran": "\\bIran(ian)?\\b", "Iraq": "\\bIraq", "Syria": "Syria", "Saudi Arabia": "Saudi", "Turkey": "\\bTurkey\\b|Turkish|T\u00fcrkiye"}, "Africa": {"Nigeria": "Nigeria", "South Africa": "South Africa", "Egypt": "Egypt", "Kenya": "Kenya", "Ethiopia": "Ethiopia", "Sudan": "\\bSudan", "Congo": "Congo"}}''').values() for k,v in g.items()}
out=[]
for name,url,title,desc,link,day in raw:
    text=" ".join(html.unescape(re.sub("<[^>]+>"," ",desc)).split())
    if len(text)>200: text=text[:200].rsplit(" ",1)[0]+"..."
    topics=[v for k,v in {"business":"Business","Business":"Business","startups":"Startups","marketing":"Marketing","fashion":"Fashion","olitics":"Politics","world":"World"}.items() if k in url] or ["World"]
    topics+=[k for k,rx in PLACES.items() if re.search(rx,title+" "+text)]
    out.append([title,",".join(dict.fromkeys(topics)),text,link,name,"",day])
if not out: raise SystemExit("no stories; keeping the old file")
try: old=json.load(open("data.json"))["items"]
except FileNotFoundError: old=[]
cut=(datetime.date.today()-datetime.timedelta(days=183)).isoformat()
seen={};
for n in old+out:
    if n[6]>=cut: seen.setdefault(n[3],n)
items=sorted(seen.values(),key=lambda n:n[6],reverse=True)
json.dump({"date":datetime.date.today().strftime("%B %d, %Y"),"items":items},open("data.json","w"))
