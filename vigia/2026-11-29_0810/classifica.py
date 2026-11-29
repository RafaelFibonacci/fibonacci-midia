import json,glob,re
from datetime import datetime,timezone,timedelta
BR=timezone(timedelta(hours=-3))
agora=datetime.now(timezone.utc)
def dt(s):
    if not s: return None
    s=s.replace('Z','+00:00'); s=re.sub(r'\.(\d{6})\d*',r'.\1',s)
    return datetime.fromisoformat(s)
def hm(h,m): return f"{h}h" if m==0 else f"{h}h{m:02d}"
def lista(xs): return xs[0] if len(xs)==1 else ", ".join(xs[:-1])+" e "+xs[-1]
DN={0:"domingo",1:"segunda",2:"terça",3:"quarta",4:"quinta",5:"sexta",6:"sábado",7:"domingo"}
def quando(cron):
    c=cron.split()
    if c[0].startswith("CRON_TZ="): c=c[1:]
    mi,h,dom,mon,dow=c; m=int(mi)
    faixa=re.fullmatch(r'(\d+)-(\d+)',h)
    horas=("das %s às %s"%(hm(int(faixa[1]),m),hm(int(faixa[2]),m))) if faixa else "às "+lista([hm(int(x),m) for x in h.split(',')])
    if dom!="*":
        ps=[]
        for p in dom.split(','):
            a=p.split('-'); ps.append(a[0]+" a "+a[1] if len(a)==2 else a[0])
        pref=("Dia " if (len(ps)==1 and ' a ' not in ps[0]) else "Dias ")+lista(ps)
        return pref+", "+(("de hora em hora, " if faixa else "")+horas)
    if dow=="*":
        return ("De hora em hora, "+horas) if faixa else "Todo dia "+horas
    if dow=="1-5":
        return ("De hora em hora, "+horas+", de segunda a sexta") if faixa else "De segunda a sexta, "+horas
    ds=lista([DN[int(x)] for x in dow.split(',')]); ds=ds[0].upper()+ds[1:]
    return ds+", "+(("de hora em hora, " if faixa else "")+horas)
ts=[]
for f in sorted(glob.glob('pag_*.json'),key=lambda x:int(re.findall(r'\d+',x)[0])): ts+=json.load(open(f))
ids=[t['id'] for t in ts]; assert len(ids)==len(set(ids))
itens=[]
for t in ts:
    if t['name'].startswith("Vigia das Automações") or not t.get('cron_expression'): continue
    lr=t.get('last_run'); sr=t.get('suspension_reason') or ""; mot=None
    nx=dt(t.get('next_run_at'))
    if not t['enabled'] and sr:
        e="pausada"; mot="O Mac está fora do ar. Ligue o Mac e deixe o app Claude aberto; a tarefa volta sozinha." if sr=="device_absent" else f"Pausada pelo sistema ({sr}). Peça ao Claude para conferir."
    elif not t['enabled']: e="desligada"
    elif lr and not (lr['status'].endswith("SUCCEEDED") or lr['status'].endswith("RUNNING")):
        e="falha"; mot="A última rodada terminou com erro. Peça ao Claude para conferir."
    elif nx and nx < agora-timedelta(minutes=45):
        e="atrasada"; mot="A rodada prevista não aconteceu. Peça ao Claude para conferir."
    elif not lr and not t.get('last_fired_at'): e="nunca"
    else: e="ok"
    it={"id":t['id'],"nome":t['name'],"grupo":"Ateliê" if t['name'].startswith("Ateliê") else "Fibonacci","estado":e}
    if mot: it["motivo"]=mot
    it.update({"ultima":(lr or {}).get('fired_at') or t.get('last_fired_at'),"proxima":t.get('next_run_at') or None,"quando":quando(t['cron_expression']),"mac":bool(t['mac'])})
    itens.append(it)
FIB=[i for i in itens if i['grupo']=="Fibonacci"]; ATL=[i for i in itens if i['grupo']=="Ateliê"]
iso=agora.astimezone(BR).isoformat(timespec='seconds')
json.dump({"saude":{"em":iso,"itens":FIB},"atualizado":iso},open('saude_fib.json','w'),ensure_ascii=False,indent=1)
json.dump({"saude":{"em":iso,"itens":ATL},"atualizado":iso},open('saude_atl.json','w'),ensure_ascii=False,indent=1)
def ant(f):
    try: return {i['id']:i for i in json.load(open(f))['saude']['itens']}
    except Exception: return {}
pf=ant('pro/conteudo/saude.json'); pa=ant('atelie/automacoes/saude.json')
prob=[];volta=[]
for i in itens:
    a=(pa.get(i['id']) or pf.get(i['id'])) if i['grupo']=="Ateliê" else pf.get(i['id'])
    ae=a['estado'] if a else None
    R=("falha","pausada","atrasada")
    if i['estado'] in R and ae!=i['estado']: prob.append((i['nome'],ae,i['estado']))
    if i['estado']=="ok" and ae in R: volta.append((i['nome'],ae))
    if a and (a.get('quando')!=i['quando'] or a.get('mac')!=i['mac']): print("DIF",i['nome'],'|',a.get('quando'),'->',i['quando'],'| mac',a.get('mac'),'->',i['mac'])
    if ae!=i['estado']: print("MUDOU",i['nome'],ae,'->',i['estado'])
print(iso,"total",len(itens),"FIB",len(FIB),"ATL",len(ATL))
print("sumidas:",[v['nome'] for k,v in {**pf,**pa}.items() if k not in ids])
print("PROB",prob);print("VOLTA",volta)
from collections import Counter
print(Counter(i['estado'] for i in itens))
for i in itens: print(i['estado'],i['mac'],i['nome'],'|',i['quando'])
