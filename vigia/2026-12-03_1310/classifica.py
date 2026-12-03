import json,glob,re
from datetime import datetime,timezone,timedelta
BRT=timezone(timedelta(hours=-3))
agora=datetime.now(timezone.utc)
def dt(s):
    if not s: return None
    s=s.replace("Z","+00:00")
    m=re.match(r"(.*\.\d{6})\d*(\+.*)",s)
    if m: s=m.group(1)+m.group(2)
    return datetime.fromisoformat(s)
ts=[]
for f in sorted(glob.glob("pag_*.json"),key=lambda x:int(re.findall(r"\d+",x)[-1])):
    ts+=json.load(open(f))
ids=[t["id"] for t in ts]; assert len(ids)==len(set(ids))
def hm(h,m): return f"{h}h{m:02d}" if m else f"{h}h"
def lista(xs):
    xs=list(xs); return xs[0] if len(xs)==1 else ", ".join(xs[:-1])+" e "+xs[-1]
DS={0:"domingo",1:"segunda",2:"terça",3:"quarta",4:"quinta",5:"sexta",6:"sábado",7:"domingo"}
def quando(cron):
    p=cron.split(); 
    if p[0].startswith("CRON_TZ="): assert p[0]=="CRON_TZ=America/Sao_Paulo",cron; p=p[1:]
    mi,ho,dom,mon,dow=p; assert mon=="*" and mi.isdigit(); mi=int(mi)
    faixa=re.fullmatch(r"(\d+)-(\d+)",ho)
    if faixa: horas="de hora em hora, das %s às %s"%(hm(int(faixa[1]),mi),hm(int(faixa[2]),mi)); hfaixa=True
    else: horas="às "+lista(hm(int(h),mi) for h in ho.split(",")); hfaixa=False
    if dom!="*":
        assert dow=="*"
        partes=[]; n=0
        for seg in dom.split(","):
            if "-" in seg: a,b=seg.split("-"); partes.append(f"{a} a {b}"); n+=2
            else: partes.append(seg); n+=1
        dias=("Dia " if n==1 else "Dias ")+lista(partes)
        return f"{dias}, {horas}"
    if dow=="*":
        if hfaixa: return horas[0].upper()+horas[1:]
        return "Todo dia "+horas
    if dow=="1-5":
        if hfaixa: return horas[0].upper()+horas[1:]+", de segunda a sexta"
        return "De segunda a sexta, "+horas
    d=lista(DS[int(x)] for x in dow.split(","))
    d=d[0].upper()+d[1:]
    return f"{d}, {horas}"
FIB=[];ATL=[]
for t in ts:
    if t["name"].startswith("Vigia das Automações") or not t.get("cron_expression"): continue
    lr=t.get("last_run"); en=t["enabled"]; susp=t.get("suspension_reason") or ""; nx=dt(t.get("next_run_at"))
    motivo=None
    if not en and susp:
        e="pausada"; motivo=("O Mac está fora do ar. Ligue o Mac e deixe o app Claude aberto; a tarefa volta sozinha." if susp=="device_absent" else f"Pausada pelo sistema ({susp}). Peça ao Claude para conferir.")
    elif not en: e="desligada"
    elif lr and not (lr["status"].endswith("SUCCEEDED") or lr["status"].endswith("RUNNING")):
        e="falha"; motivo="A última rodada terminou com erro. Peça ao Claude para conferir."
    elif en and nx and nx<agora-timedelta(minutes=45):
        e="atrasada"; motivo="A rodada prevista não aconteceu. Peça ao Claude para conferir."
    elif en and not lr and not t.get("last_fired_at"): e="nunca"
    else: e="ok"
    it=dict(id=t["id"],nome=t["name"],grupo="Ateliê" if t["name"].startswith("Ateliê") else "Fibonacci",estado=e)
    if motivo: it["motivo"]=motivo
    it["ultima"]=(lr or {}).get("fired_at") or t.get("last_fired_at")
    it["proxima"]=t.get("next_run_at") or None
    it["quando"]=quando(t["cron_expression"]); it["mac"]=bool(t["mac"])
    (ATL if it["grupo"]=="Ateliê" else FIB).append(it)
iso=agora.astimezone(BRT).isoformat(timespec="seconds")
for nome,L in (("saude_fib.json",FIB),("saude_atl.json",ATL)):
    json.dump({"saude":{"em":iso,"itens":L},"atualizado":iso},open(nome,"w"),ensure_ascii=False,indent=1)
pf=json.load(open("pro/conteudo/saude.json"))["saude"]["itens"]; pa=json.load(open("atelie/automacoes/saude.json"))["saude"]["itens"]
print("campos anteriores:",sorted(pf[0].keys()), "| exemplo ultima/proxima:",pf[0].get("ultima"),pf[0].get("proxima"))
af={i["id"]:i for i in pf}; aa={i["id"]:i for i in pa}
prob=[];volta=[]
RUIM=("falha","pausada","atrasada")
for it in FIB+ATL:
    ant=(aa.get(it["id"]) or af.get(it["id"])) if it["grupo"]=="Ateliê" else af.get(it["id"])
    ae=ant["estado"] if ant else None
    if ant and ant.get("quando")!=it["quando"]: print("QUANDO difere:",it["nome"],"|",ant.get("quando"),"->",it["quando"])
    if ant and ant.get("mac")!=it["mac"]: print("MAC difere:",it["nome"])
    if it["estado"] in RUIM and ae!=it["estado"]: prob.append((it["nome"],ae,it["estado"],it.get("motivo")))
    if it["estado"]=="ok" and ae in RUIM: volta.append((it["nome"],ae))
    if ae!=it["estado"]: print("mudou:",it["nome"],ae,"->",it["estado"])
print("sumiram:",[v["nome"] for k,v in {**af,**aa}.items() if k not in {i['id'] for i in FIB+ATL}])
print("PROBLEMA:",prob); print("VOLTA:",volta)
from collections import Counter
c=Counter(i["estado"] for i in FIB+ATL); print(c, "FIB",len(FIB),"ATL",len(ATL), "total lido",len(ts), iso)
print("ok",c["ok"]+c["nunca"],"atencao",c["falha"]+c["pausada"]+c["atrasada"],"desligadas",c["desligada"])
