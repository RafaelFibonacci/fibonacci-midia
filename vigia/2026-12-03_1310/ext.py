import json,sys
src,n=sys.argv[1],sys.argv[2]
raw=json.load(open(src))
txt=raw[0]["text"]
try: d=json.loads(txt)
except Exception: d=json.JSONDecoder().raw_decode(txt)[0]
out=[]
for t in d["data"]:
    lr=t.get("last_run")
    out.append(dict(id=t["id"],name=t.get("name"),cron_expression=t.get("cron_expression") or "",enabled=t.get("enabled",False),next_run_at=t.get("next_run_at"),last_fired_at=t.get("last_fired_at"),suspension_reason=t.get("suspension_reason") or "",ended_reason=t.get("ended_reason") or "",last_run=(dict(status=lr.get("status"),fired_at=lr.get("fired_at"),finished_at=lr.get("finished_at")) if lr else None),mac="Claude_Browser" in json.dumps(t.get("derived_state",{}),ensure_ascii=False)))
json.dump(out,open(f"pag_{n}.json","w"),ensure_ascii=False,indent=1)
print(len(out),"has_more",d.get("has_more"),"cursor",d.get("next_cursor"))
for o in out: print(" ",o["id"],o["enabled"],o["cron_expression"],"|",o["name"])
