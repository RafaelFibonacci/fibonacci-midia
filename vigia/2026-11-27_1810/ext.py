import json,sys
src,out=sys.argv[1],sys.argv[2]
arr=json.load(open(src))
page=json.loads(arr[0]["text"])
items=[]
for t in page["data"]:
    lr=t.get("last_run") or None
    items.append({"id":t["id"],"name":t.get("name"),"cron_expression":t.get("cron_expression") or "","enabled":t.get("enabled"),
      "next_run_at":t.get("next_run_at"),"last_fired_at":t.get("last_fired_at"),"suspension_reason":t.get("suspension_reason") or "",
      "ended_reason":t.get("ended_reason") or "",
      "last_run":({"status":lr.get("status"),"fired_at":lr.get("fired_at"),"finished_at":lr.get("finished_at")} if lr else None),
      "mac":"Claude_Browser" in json.dumps(t,ensure_ascii=False)})
json.dump(items,open(out,"w"),ensure_ascii=False,indent=1)
for i in items: print(json.dumps(i,ensure_ascii=False))
print("has_more",page.get("has_more"),"cursor",page.get("next_cursor"), "extra", arr[1:] and [a.get("text","")[:200] for a in arr[1:]])
