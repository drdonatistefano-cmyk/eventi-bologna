import json,sys,os
sys.path.insert(0,"scripts"); import ticketone_date as D
V=json.load(open("scripts/_vuoi.json"));M={};o={}
for k,(g,i) in V.items():
    if g not in M: M[g]=D.tutte(g,pausa=.2) or []
    p=next((p for p in M[g] if p["productId"]==i),None)
    print("GEO",json.dumps([k,(D._le(p).get("location") if p else None)],ensure_ascii=False))
