import json,sys
src,n=sys.argv[1],sys.argv[2]
raw=json.load(open(src))
txt="".join(x.get("text","") for x in raw)
# o texto pode ter uma nota depois do JSON
d,_=json.JSONDecoder().raw_decode(txt.lstrip())
out=[]
for t in d["data"]:
    lr=t.get("last_run")
    out.append({"id":t["id"],"name":t.get("name"),"cron_expression":t.get("cron_expression"),"enabled":t.get("enabled"),
      "next_run_at":t.get("next_run_at"),"last_fired_at":t.get("last_fired_at"),"suspension_reason":t.get("suspension_reason",""),
      "ended_reason":t.get("ended_reason",""),
      "last_run":({"status":lr.get("status"),"fired_at":lr.get("fired_at"),"finished_at":lr.get("finished_at")} if lr else None),
      "mac":"Claude_Browser" in json.dumps(t.get("derived_state",{}),ensure_ascii=False)})
json.dump(out,open(f"pag_{n}.json","w"),ensure_ascii=False,indent=1)
for o in out: print(o["name"],"|",o["cron_expression"],"|",o["enabled"])
print("has_more",d.get("has_more"),"cursor",d.get("next_cursor"))
