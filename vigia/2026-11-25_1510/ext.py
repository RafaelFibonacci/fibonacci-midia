import json,sys
f,n=sys.argv[1],sys.argv[2]
d=json.loads(json.load(open(f))[0]["text"])
out=[]
for t in d["data"]:
    lr=t.get("last_run")
    out.append(dict(id=t["id"],name=t.get("name"),cron_expression=t.get("cron_expression"),enabled=t.get("enabled"),next_run_at=t.get("next_run_at"),last_fired_at=t.get("last_fired_at"),suspension_reason=t.get("suspension_reason",""),ended_reason=t.get("ended_reason",""),last_run=({k:lr.get(k) for k in("status","fired_at","finished_at")} if lr else None),mac="Claude_Browser" in json.dumps(t,ensure_ascii=False)))
json.dump(out,open(f"pag_{n}.json","w"),ensure_ascii=False,indent=1)
for o in out: print(o["name"],"|",o["cron_expression"],"|",o["enabled"],o["suspension_reason"],o["ended_reason"],(o["last_run"] or {}).get("status"))
print(d.get("has_more"),d.get("next_cursor"))
