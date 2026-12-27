import json,urllib.error,urllib.request,urllib.parse,time
B="https://public-api.eventim.com/websearch/search/api/exploration/"
def g(p):
    try:
        r=urllib.request.Request(B+p,headers={"User-Agent":"Mozilla/5.0 (compatible; AchEvents/1.0; +https://achevents.com)","Accept":"application/json","Accept-Language":"it-IT"})
        return json.loads(urllib.request.urlopen(r,timeout=40).read())
    except urllib.error.HTTPError as e: return {"ERR":e.code,"t":e.read()[:300].decode("utf8","replace")}
    except Exception as e: return {"ERR":str(e)}
W="webId=web__ticketone-it&language=it"
def m(n,p,dett=0):
    d=g(p); time.sleep(.7); X=d.get("products") or []
    print("##",n,p[len(W)+14:200],{k:(v if not isinstance(v,(list,dict)) else len(v)) for k,v in d.items()})
    if dett and X: print("   P",json.dumps(X[0],ensure_ascii=False)[:1500])
    if X: print("   date",[ (x["typeAttributes"]["liveEntertainment"]["startDate"][:10],x["typeAttributes"]["liveEntertainment"]["location"]["city"],x["name"][:20]) for x in X[:3]+X[-2:]])
    return d
m("citta id",f"v1/products?{W}&page=1&city_ids=215&categories=Teatro&sort=DateAsc",1)
m("citta top",f"v1/products?{W}&page=1&city_ids=215&categories=Teatro&sort=DateAsc&top=100")
m("citta stock",f"v1/products?{W}&page=1&city_ids=215&categories=Teatro&sort=DateAsc&in_stock=true&top=50")
m("nome citta",f"v1/products?{W}&page=1&search_term=Assisi&categories=Teatro&sort=DateAsc")
m("gruppo id",f"v1/products?{W}&page=1&product_group_ids=3476680&sort=DateAsc")
m("gruppo id2",f"v1/products?{W}&page=1&productGroupId=3476680&sort=DateAsc")
m("gruppo id3",f"v1/products?{W}&page=1&product_group_id=3476680&sort=DateAsc")
m("nome gruppo",f"v1/products?{W}&page=1&search_term={urllib.parse.quote('Arturo Brachetti in SOLO - The Legend of quick change')}&sort=DateAsc&city_ids=215")
d=m("citta concerti",f"v1/products?{W}&page=2&city_ids=215&categories=Concerti&sort=DateAsc&in_stock=true")
d=g(f"v2/productGroups?{W}&page=1&search_term=Assisi&categories=Teatro&sort=DateAsc&in_stock=true")
for G in d.get("productGroups",[])[:6]: print(G["name"][:40],G["productCount"],[(x["typeAttributes"]["liveEntertainment"]["startDate"][:10],x["typeAttributes"]["liveEntertainment"]["location"]["city"]) for x in G["products"]])
