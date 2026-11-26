import json,sys
src,dst=sys.argv[1],sys.argv[2]
raw=json.load(open(src))
txt=raw[0]["text"] if isinstance(raw,list) else raw
# pode haver nota depois do JSON
dec=json.JSONDecoder(); pg,_=dec.raw_decode(txt.lstrip())
out=[]
for t in pg.get("data",[]):
    lr=t.get("last_run")
    out.append({"id":t["id"],"name":t.get("name"),"cron_expression":t.get("cron_expression"),"enabled":t.get("enabled"),
      "next_run_at":t.get("next_run_at"),"last_fired_at":t.get("last_fired_at"),"suspension_reason":t.get("suspension_reason",""),
      "ended_reason":t.get("ended_reason",""),
      "last_run":({"status":lr.get("status"),"fired_at":lr.get("fired_at"),"finished_at":lr.get("finished_at")} if lr else None),
      "mac":"Claude_Browser" in json.dumps(t,ensure_ascii=False)})
json.dump(out,open(dst,"w"),ensure_ascii=False,indent=1)
print(len(out),"itens | has_more:",pg.get("has_more"),"| next_cursor:",pg.get("next_cursor"))
for o in out: print(" ",o["id"],o["name"],o["enabled"],o["suspension_reason"],(o["last_run"] or {}).get("status"))
