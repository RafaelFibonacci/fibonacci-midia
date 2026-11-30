import json,sys
src,n=sys.argv[1],sys.argv[2]
raw=json.load(open(src))
page=json.loads(raw[0]['text'])
out=[]
for t in page['data']:
    lr=t.get('last_run')
    out.append({"id":t['id'],"name":t.get('name'),"cron_expression":t.get('cron_expression') or "","enabled":t.get('enabled',False),
      "next_run_at":t.get('next_run_at'),"last_fired_at":t.get('last_fired_at'),"suspension_reason":t.get('suspension_reason') or "",
      "ended_reason":t.get('ended_reason') or "",
      "last_run":({"status":lr.get('status'),"fired_at":lr.get('fired_at'),"finished_at":lr.get('finished_at')} if lr else None),
      "mac":"Claude_Browser" in json.dumps(t,ensure_ascii=False)})
json.dump(out,open(f'pag_{n}.json','w'),ensure_ascii=False,indent=1)
print(len(out),'has_more',page.get('has_more'),'cursor',page.get('next_cursor'))
for o in out: print(' ',o['name'],'|',o['enabled'],'|',o['cron_expression'])
