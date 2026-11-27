import json,glob,re,os
from datetime import datetime,timezone,timedelta
P=os.path.dirname(os.path.abspath(__file__))
BRT=timezone(timedelta(hours=-3))
agora=datetime.now(timezone.utc)
def dt(s):
    if not s: return None
    s=s.replace("Z","+00:00")
    m=re.match(r"(.*\.\d{6})\d*(\+.*)",s)
    if m: s=m.group(1)+m.group(2)
    return datetime.fromisoformat(s)
def hm(h,m): return f"{h}h{m:02d}" if m else f"{h}h"
def lista(xs): return xs[0] if len(xs)==1 else ", ".join(xs[:-1])+" e "+xs[-1]
DS={0:"domingo",1:"segunda",2:"terça",3:"quarta",4:"quinta",5:"sexta",6:"sábado",7:"domingo"}
def quando(cron):
    c=cron.split()
    if c[0].startswith("CRON_TZ="): c=c[1:]
    mi,ho,dom,mon,dow=c
    mi=int(mi)
    # dias
    if dom!="*":
        partes=[]
        for p in dom.split(","):
            partes.append(p.replace("-"," a "))
        pre=("Dia " if (len(partes)==1 and "a" not in partes[0]) else "Dias ")+lista(partes)
    elif dow=="1-5": pre="Dias úteis"
    elif dow!="*":
        pre=lista([DS[int(x)] for x in dow.split(",")]); pre=pre[0].upper()+pre[1:]
    else: pre=None
    if "-" in ho and "," not in ho:
        a,b=map(int,ho.split("-"))
        h=f"de hora em hora, das {hm(a,mi)} às {hm(b,mi)}"
        return (pre+", "+h) if pre else h[0].upper()+h[1:]
    hs=[hm(int(x),mi) for x in ho.split(",")]
    if pre is None:
        return "Todo dia às "+hs[0] if len(hs)==1 else "Todo dia, às "+lista(hs)
    return pre+", às "+lista(hs)
ts=[]
for f in sorted(glob.glob(P+"/pag_*.json"),key=lambda x:int(re.findall(r"pag_(\d+)",x)[0])):
    ts+=json.load(open(f))
ids=[t["id"] for t in ts]; assert len(ids)==len(set(ids)),"duplicado"
itens=[]
for t in ts:
    if t["name"].startswith("Vigia das Automações") or not t.get("cron_expression"): continue
    lr=t.get("last_run"); sr=t.get("suspension_reason") or ""
    nx=dt(t.get("next_run_at")); motivo=None
    if not t["enabled"] and sr:
        e="pausada"
        motivo="O Mac está fora do ar. Ligue o Mac e deixe o app Claude aberto; a tarefa volta sozinha." if sr=="device_absent" else f"Pausada pelo sistema ({sr}). Peça ao Claude para conferir."
    elif not t["enabled"]: e="desligada"
    elif lr and not (lr["status"].endswith("SUCCEEDED") or lr["status"].endswith("RUNNING")):
        e="falha"; motivo="A última rodada terminou com erro. Peça ao Claude para conferir."
    elif nx and nx<agora-timedelta(minutes=45):
        e="atrasada"; motivo="A rodada prevista não aconteceu. Peça ao Claude para conferir."
    elif not lr and not t.get("last_fired_at"): e="nunca"
    else: e="ok"
    it={"id":t["id"],"nome":t["name"],"grupo":"Ateliê" if t["name"].startswith("Ateliê") else "Fibonacci","estado":e}
    if motivo: it["motivo"]=motivo
    it["ultima"]=(lr or {}).get("fired_at") or t.get("last_fired_at")
    it["proxima"]=t.get("next_run_at") or None
    it["quando"]=quando(t["cron_expression"]); it["mac"]=bool(t["mac"])
    itens.append(it)
FIB=[i for i in itens if i["grupo"]=="Fibonacci"]; ATL=[i for i in itens if i["grupo"]=="Ateliê"]
em=agora.astimezone(BRT).replace(microsecond=0).isoformat()
json.dump({"saude":{"em":em,"itens":FIB},"atualizado":em},open(P+"/saude_fib.json","w"),ensure_ascii=False,indent=1)
json.dump({"saude":{"em":em,"itens":ATL},"atualizado":em},open(P+"/saude_atl.json","w"),ensure_ascii=False,indent=1)
pro=json.load(open(P+"/pro/conteudo/saude.json")); atl=json.load(open(P+"/atelie/automacoes/saude.json"))
print("atualizado anterior:",pro.get("atualizado"),atl.get("atualizado"))
ap={i["id"]:i for i in pro["saude"]["itens"]}; aa={i["id"]:i for i in atl["saude"]["itens"]}
RUIM={"falha","pausada","atrasada"}
prob=[];volta=[]
for i in itens:
    ant=(aa.get(i["id"]) or ap.get(i["id"])) if i["grupo"]=="Ateliê" else ap.get(i["id"])
    if ant and ant.get("quando")!=i["quando"]: print("QUANDO difere:",i["nome"],"|",ant.get("quando"),"|",i["quando"])
    a=ant["estado"] if ant else None
    if i["estado"] in RUIM and a!=i["estado"]: prob.append((i["nome"],i["grupo"],a,i["estado"]))
    if i["estado"]=="ok" and a in RUIM: volta.append((i["nome"],i["grupo"],a))
    if a!=i["estado"]: print("MUDOU:",i["nome"],a,"->",i["estado"])
print("sumiram:",[v["nome"] for k,v in {**ap,**aa}.items() if k not in ids])
print("agora",em,"total",len(itens),"FIB",len(FIB),"ATL",len(ATL))
from collections import Counter
print(Counter(i["estado"] for i in itens))
for i in itens:
    if i["estado"] not in("ok","desligada"): print(" ",i["estado"],i["nome"])
print("PROBLEMA:",prob); print("VOLTA:",volta)
