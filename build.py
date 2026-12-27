import os,time,re,html,json,datetime,requests,feedparser
FEEDS=[("Al Jazeera","https://www.aljazeera.com/xml/rss/all.xml"),
("DW","https://rss.dw.com/rdf/rss-en-all"),
("France 24","https://www.france24.com/en/rss"),
("Sky News","https://feeds.skynews.com/feeds/rss/world.xml"),
("CBS News","https://www.cbsnews.com/latest/rss/world"),
("ABC News","https://abcnews.go.com/abcnews/internationalheadlines"),
("CBC","https://www.cbc.ca/webfeed/rss/rss-world"),
("ABC Australia","https://www.abc.net.au/news/feed/51120/rss.xml"),
("New York Post","https://nypost.com/politics/feed/"),
("Washington Times","https://www.washingtontimes.com/rss/headlines/news/politics/"),
("The Hill","https://thehill.com/feed/"),
("The Hindu","https://www.thehindu.com/news/international/feeder/default.rss"),
("Japan Times","https://www.japantimes.co.jp/feed/"),
("SCMP","https://www.scmp.com/rss/91/feed"),
("Africanews","https://www.africanews.com/feed/rss"),
("CNBC","https://www.cnbc.com/id/10001147/device/rss/rss.html?type=business"),
("Entrepreneur","https://www.entrepreneur.com/latest.rss?type=business"),
("Inc.","https://www.inc.com/rss?type=startups"),
("The Verge","https://www.theverge.com/rss/index.xml"),
("BBC","https://feeds.bbci.co.uk/news/world/africa/rss.xml"),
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
        for e in feedparser.parse(r.content).entries[:10]:
            t=e.get("published_parsed")
            raw.append((name,url,e.title,e.get("summary",""),e.link,"%04d-%02d-%02d"%tuple(t[:3]) if t else datetime.date.today().isoformat()))
    except Exception as x: print("skipped",url,x)
PLACES={k:v for g in json.loads(r'''{"Americas": {"United States": "\\bU\\.?S\\.?\\b|America", "Canada": "Canad", "Mexico": "Mexic", "Brazil": "Brazil", "Argentina": "Argentin", "Cuba": "\\bCuba", "Venezuela": "Venezuel", "Colombia": "Colombia"}, "Europe": {"United Kingdom": "\\bUK\\b|Britain|British", "France": "France|French", "Germany": "German", "Italy": "Italy|Italian", "Spain": "Spain|Spanish", "Poland": "Poland|Polish", "Ukraine": "Ukrain", "Russia": "Russia"}, "Asia and Pacific": {"China": "China|Chinese", "Japan": "Japan", "South Korea": "South Korea", "India": "\\bIndia\\b|\\bIndian\\b", "Pakistan": "Pakistan", "Bangladesh": "Bangladesh", "Indonesia": "Indonesia", "Philippines": "Philippin|Filipino", "Australia": "Australia"}, "Middle East": {"Israel": "Israel", "Gaza and West Bank": "Gaza|Palestin|West Bank", "Iran": "\\bIran(ian)?\\b", "Iraq": "\\bIraq", "Syria": "Syria", "Saudi Arabia": "Saudi", "Turkey": "\\bTurkey\\b|Turkish|T\u00fcrkiye"}, "Africa": {"Nigeria": "Nigeria", "South Africa": "South Africa", "Egypt": "Egypt", "Kenya": "Kenya", "Ethiopia": "Ethiopia", "Sudan": "\\bSudan", "Congo": "Congo"}}''').values() for k,v in g.items()}
# one-time backfill of the last 90 days from The Guardian
key=os.environ.get("GUARDIAN_KEY")
today=datetime.date.today()
try: have={n[6] for n in json.load(open("data.json"))["items"] if n[4]=="The Guardian"}
except FileNotFoundError: have=set()
print("Guardian key found:",bool(key),"| days of Guardian stories saved:",len(have))
if key and len(have)<60:
    for back in range(1,91):
        d=(today-datetime.timedelta(days=back)).isoformat()
        try:
            r=requests.get("https://content.guardianapis.com/search",timeout=20,params={"api-key":key,"from-date":d,"to-date":d,"page-size":20,"show-fields":"trailText","section":"world|business|politics|us-news|fashion"})
            r.raise_for_status()
            for x in r.json()["response"]["results"]:
                raw.append(("The Guardian",x["sectionId"],x["webTitle"],x.get("fields",{}).get("trailText",""),x["webUrl"],d))
        except Exception as e: print("backfill skipped",d,type(e).__name__)
        time.sleep(1.1)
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
cut=(datetime.date.today()-datetime.timedelta(days=90)).isoformat()
seen={};
for n in old+out:
    if n[6]>=cut: seen.setdefault(n[3],n)
items=sorted(seen.values(),key=lambda n:n[6],reverse=True)
json.dump({"date":datetime.date.today().strftime("%B %d, %Y"),"items":items},open("data.json","w"))
