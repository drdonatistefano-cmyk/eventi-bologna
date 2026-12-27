import json,urllib.error,urllib.request,urllib.parse,time
B="https://public-api.eventim.com/websearch/search/api/exploration/"
def g(p):
    try:
        r=urllib.request.Request(B+p,headers={"User-Agent":"Mozilla/5.0 (compatible; AchEvents/1.0; +https://achevents.com)","Accept":"application/json","Accept-Language":"it-IT"})
        return json.loads(urllib.request.urlopen(r,timeout=40).read())
    except urllib.error.HTTPError as e: return {"ERR":e.code,"t":e.read()[:200].decode("utf8","replace")}
    except Exception as e: return {"ERR":str(e)}
W="webId=web__ticketone-it&language=it&page=1"
def mostra(n,p):
    d=g(p); time.sleep(1)
    print("##",n,p[:170]); print("   ",{k:(v if not isinstance(v,(list,dict)) else len(v)) for k,v in d.items()})
    for G in d.get("productGroups",[])[:4]:
        P=G.get("products",[]); print("   G",G.get("productGroupId"),G.get("name"),"count",G.get("productCount"),"prodotti",len(P),G.get("status"),[ (x["productId"],x["typeAttributes"]["liveEntertainment"]["startDate"][:10],x["typeAttributes"]["liveEntertainment"]["location"]["city"],x["status"]) for x in P[:40]])
    for x in d.get("products",[])[:8]: print("   P",x["productId"],x["name"],x["typeAttributes"]["liveEntertainment"]["startDate"][:10],x["typeAttributes"]["liveEntertainment"]["location"],x["status"],x.get("url"))
q=urllib.parse.quote
for nome,data,citta in (("Arturo Brachetti","2027-01-16","Roma"),("Max Pezzali","2027-02-06","Casalecchio di Reno"),("U2","2027-07-09","Milano"),("Quinto potere","2027-02-05","Roma"),("Enrico Brignano","2027-01-23","Assisi"),("Bryan Adams","2027-02-07","Bologna")):
    mostra("v2 nome",f"v2/productGroups?{W}&search_term={q(nome)}")
    mostra("v2 nome+data",f"v2/productGroups?{W}&search_term={q(nome)}&date_from={data}&date_to={data}")
    mostra("v1 products",f"v1/products?{W}&search_term={q(nome)}&date_from={data}&date_to={data}")
    mostra("v1 products citta",f"v1/products?{W}&search_term={q(nome)}&city_names={q(citta)}")
for u in ("21903808","21880047"): mostra("id",f"v1/products?{W}&search_term={u}"); mostra("id2",f"v1/products/{u}?webId=web__ticketone-it&language=it")
