import json,sys
f,dest=sys.argv[1],sys.argv[2]
arr=json.load(open(f))
out=[]
for it in arr:
    try: d=json.loads(it['text'])
    except Exception: continue
    print('has_more',d.get('has_more'),'cursor',d.get('next_cursor'))
    for x in d['data']:
        lr=x.get('last_run')
        pr=(x.get('derived_state') or {}).get('prompt') or ''
        out.append({"id":x['id'],"name":x.get('name'),"cron_expression":x.get('cron_expression'),"enabled":x.get('enabled'),"next_run_at":x.get('next_run_at'),"last_fired_at":x.get('last_fired_at'),"suspension_reason":x.get('suspension_reason',''),"ended_reason":x.get('ended_reason',''),
        "last_run":({"status":lr.get('status'),"fired_at":lr.get('fired_at'),"finished_at":lr.get('finished_at')} if lr else None),
        "mac":"Claude_Browser" in pr})
json.dump(out,open(dest,'w'),ensure_ascii=False,indent=1)
for o in out: print(o)
