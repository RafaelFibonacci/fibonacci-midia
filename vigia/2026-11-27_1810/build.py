import json,glob,re
from datetime import datetime,timezone,timedelta
BR=timezone(timedelta(hours=-3))
now=datetime.now(timezone.utc)
def p(s):
    if not s: return None
    s=s.replace("Z","+00:00")
    m=re.match(r"(.*\.\d{6})\d*(\+.*)",s)
    if m: s=m.group(1)+m.group(2)
    return datetime.fromisoformat(s)
def iso(d): return d.astimezone(BR).replace(microsecond=0).isoformat() if d else None
def hh(h,m): return f"{h}h{m:02d}" if m else f"{h}h"
def lista(xs): return xs[0] if len(xs)==1 else ", ".join(xs[:-1])+" e "+xs[-1]
DN={0:"domingo",1:"segunda",2:"terça",3:"quarta",4:"quinta",5:"sexta",6:"sábado",7:"domingo"}
def quando(cron):
    c=cron.split(" ",1)[1] if cron.startswith("CRON_TZ=") else cron
    mi,ho,dom,mon,dow=c.split()
    mi=int(mi)
    if dow=="*" : dia=None
    elif dow=="1-5": dia="Dias úteis"
    else: dia=lista([DN[int(x)] for x in dow.split(",")]).capitalize()
    if dom!="*":
        parts=[]
        for seg in dom.split(","):
            parts.append(seg.replace("-"," a "))
        dia=("Dia " if (len(parts)==1 and "a" not in parts[0]) else "Dias ")+lista(parts)
    if "-" in ho:
        a,b=map(int,ho.split("-"))
        hor=f"de hora em hora, das {hh(a,mi)} às {hh(b,mi)}"
        return (dia+", "+hor) if dia else hor.capitalize()
    hs=lista([hh(int(h),mi) for h in ho.split(",")])
    if dia is None:
        return f"Todo dia às {hs}" if "," not in ho else f"Todo dia, às {hs}"
    return f"{dia}, às {hs}"
ts=[]
for f in sorted(glob.glob("pag_*.json"),key=lambda x:int(re.findall(r"\d+",x)[-1])): ts+=json.load(open(f))
ids=[t["id"] for t in ts]; assert len(ids)==len(set(ids)),"dup"
MAC="O Mac está fora do ar. Ligue o Mac e deixe o app Claude aberto; a tarefa volta sozinha."
FIB=[];ATL=[];obs=[]
for t in ts:
    if t["name"].startswith("Vigia das Automações") or not t.get("cron_expression"): continue
    lr=t.get("last_run"); st=(lr or {}).get("status") or ""
    nxt=p(t.get("next_run_at")); mot=None
    if not t["enabled"] and t.get("suspension_reason"):
        e="pausada"; r=t["suspension_reason"]
        mot=MAC if r=="device_absent" else f"Pausada pelo sistema ({r}). Peça ao Claude para conferir."
    elif not t["enabled"]: e="desligada"
    elif lr and not (st.endswith("SUCCEEDED") or st.endswith("RUNNING") or (st.endswith("PENDING") and p(lr["fired_at"]) and now-p(lr["fired_at"])<timedelta(hours=2))):
        e="falha"; mot="A última rodada terminou com erro. Peça ao Claude para conferir."
    elif nxt and nxt<now-timedelta(minutes=45):
        e="atrasada"; mot="A rodada prevista não aconteceu. Peça ao Claude para conferir."
    elif not lr and not t.get("last_fired_at"): e="nunca"
    else: e="ok"
    if st.endswith("PENDING"): obs.append((t["name"],st,lr["fired_at"],e))
    it={"id":t["id"],"nome":t["name"],"grupo":"Ateliê" if t["name"].startswith("Ateliê") else "Fibonacci","estado":e}
    if mot: it["motivo"]=mot
    it["ultima"]=iso(p((lr or {}).get("fired_at") or t.get("last_fired_at")))
    it["proxima"]=iso(nxt); it["quando"]=quando(t["cron_expression"]); it["mac"]=bool(t["mac"])
    (ATL if it["grupo"]=="Ateliê" else FIB).append(it)
ag=iso(now)
for nome,l in (("fib",FIB),("atl",ATL)):
    json.dump({"saude":{"em":ag,"itens":l},"atualizado":ag},open(f"saude_{nome}.json","w"),ensure_ascii=False,indent=1)
pf={i["id"]:i for i in json.load(open("pro/conteudo/saude.json"))["saude"]["itens"]}
pa={i["id"]:i for i in json.load(open("atelie/automacoes/saude.json"))["saude"]["itens"]}
RUIM={"falha","pausada","atrasada"}
prob=[];volta=[]
for it in FIB+ATL:
    ant=(pa.get(it["id"]) or pf.get(it["id"])) if it["grupo"]=="Ateliê" else pf.get(it["id"])
    a=ant["estado"] if ant else None
    if ant and (ant.get("quando")!=it["quando"] or ant.get("mac")!=it["mac"]): print("DIF quando/mac:",it["nome"],ant.get("quando"),"->",it["quando"],ant.get("mac"),it["mac"])
    if it["estado"] in RUIM and a!=it["estado"]: prob.append((it["nome"],a,it["estado"]))
    if it["estado"]=="ok" and a in RUIM: volta.append((it["nome"],a))
    if a!=it["estado"]: print("MUDOU",it["nome"],a,"->",it["estado"])
sumidos=[v["nome"] for k,v in {**pf,**pa}.items() if k not in {i["id"] for i in FIB+ATL}]
print("agora",ag,"FIB",len(FIB),"ATL",len(ATL)); print("pendentes",obs); print("prob",prob); print("volta",volta); print("sumidos",sumidos)
from collections import Counter
c=Counter(i["estado"] for i in FIB+ATL); print(c)
ok=c["ok"]+c["nunca"]; at=sum(c[x] for x in RUIM)
print(f"Vigia: {c['ok']} em dia, {at} pedem atenção, {c['desligada']} desligadas (Fibonacci {len(FIB)}, Ateliê {len(ATL)}). nunca={c['nunca']}")
for b in ("—","–"):
    assert b not in open("saude_fib.json").read()+open("saude_atl.json").read()
