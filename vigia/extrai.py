import json,sys
src,dst=sys.argv[1],sys.argv[2]
raw=json.load(open(src))
page=None
for it in raw:
    if it.get('type')=='text':
        try:
            j=json.loads(it['text'])
            if 'data' in j: page=j
        except Exception: pass
out=[]
for t in page['data']:
    lr=t.get('last_run')
    out.append({"id":t['id'],"name":t.get('name'),"cron_expression":t.get('cron_expression'),"enabled":t.get('enabled'),
      "next_run_at":t.get('next_run_at'),"last_fired_at":t.get('last_fired_at'),"suspension_reason":t.get('suspension_reason',''),
      "ended_reason":t.get('ended_reason',''),
      "last_run":({"status":lr.get('status'),"fired_at":lr.get('fired_at'),"finished_at":lr.get('finished_at')} if lr else None),
      "mac":"Claude_Browser" in json.dumps(t.get('derived_state',{}),ensure_ascii=False)})
json.dump(out,open(dst,'w'),ensure_ascii=False,indent=1)
print(len(out),'has_more',page.get('has_more'),'cursor',page.get('next_cursor'))
