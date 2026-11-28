import json,glob,re,sys
from datetime import datetime,timezone,timedelta
P="/home/claude/fibonacci-midia/vigia/2026-11-28_0910"
BRT=timezone(timedelta(hours=-3))
agora=datetime.now(timezone.utc)
def dt(s):
    if not s: return None
    s=s.replace("Z","+00:00")
    s=re.sub(r"\.(\d{6})\d*",r".\1",s)
    return datetime.fromisoformat(s)
ts=[]
for f in sorted(glob.glob(P+"/pag_*.json"),key=lambda x:int(re.search(r"pag_(\d+)",x).group(1))):
    ts+=json.load(open(f))
ids=[t["id"] for t in ts]; assert len(ids)==len(set(ids)),"ids repetidos"
DS={"0":"domingo","1":"segunda","2":"terça","3":"quarta","4":"quinta","5":"sexta","6":"sábado","7":"domingo"}
def hm(h,m): return f"{int(h)}h"+(f"{int(m):02d}" if int(m) else "")
def junta(l): return l[0] if len(l)==1 else ", ".join(l[:-1])+" e "+l[-1]
def quando(cron):
    c=cron.split()
    if c[0].startswith("CRON_TZ="):
        assert c[0]=="CRON_TZ=America/Sao_Paulo",cron; c=c[1:]
    else: raise Exception("cron em UTC: "+cron)
    mi,ho,dm,mo,dw=c; assert mo=="*",cron
    # horas
    if re.fullmatch(r"\d+-\d+",ho):
        a,b=ho.split("-"); horas=f"de hora em hora, das {hm(a,mi)} às {hm(b,mi)}"; faixa=True
    else:
        horas="às "+junta([hm(h,mi) for h in ho.split(",")]); faixa=False
    # dias
    if dm!="*":
        assert dw=="*",cron
        partes=[]
        for p in dm.split(","):
            partes.append(p.replace("-"," a "))
        if "-" in dm or "," in dm: dias="dias "+junta(partes)
        else: dias="todo dia "+dm
        s=f"{dias}, {horas}"
    elif dw=="*":
        s=horas if faixa else "todo dia "+horas
    elif dw=="1-5":
        s=f"{horas}, de segunda a sexta" if faixa else f"de segunda a sexta, {horas}"
    else:
        s=junta([DS[d] for d in dw.split(",")])+", "+horas
    return s[0].upper()+s[1:]
itens=[]
for t in ts:
    if t["name"].startswith("Vigia das Automações"): continue
    if not t.get("cron_expression"): continue
    lr=t.get("last_run"); en=t.get("enabled"); sr=t.get("suspension_reason") or ""
    nx=dt(t.get("next_run_at")); motivo=None
    if not en and sr:
        estado="pausada"
        motivo=("O Mac está fora do ar. Ligue o Mac e deixe o app Claude aberto; a tarefa volta sozinha." if sr=="device_absent"
                else f"Pausada pelo sistema ({sr}). Peça ao Claude para conferir.")
    elif not en: estado="desligada"
    elif lr and not (lr["status"].endswith("SUCCEEDED") or lr["status"].endswith("RUNNING")):
        estado="falha"; motivo="A última rodada terminou com erro. Peça ao Claude para conferir."
    elif en and nx and nx<agora-timedelta(minutes=45):
        estado="atrasada"; motivo="A rodada prevista não aconteceu. Peça ao Claude para conferir."
    elif en and not lr and not t.get("last_fired_at"): estado="nunca"
    else: estado="ok"
    it={"id":t["id"],"nome":t["name"],"grupo":"Ateliê" if t["name"].startswith("Ateliê") else "Fibonacci","estado":estado}
    if motivo: it["motivo"]=motivo
    it["ultima"]=(lr or {}).get("fired_at") or t.get("last_fired_at")
    it["proxima"]=t.get("next_run_at") or None
    it["quando"]=quando(t["cron_expression"]); it["mac"]=bool(t.get("mac"))
    itens.append(it)
FIB=[i for i in itens if i["grupo"]=="Fibonacci"]; ATL=[i for i in itens if i["grupo"]=="Ateliê"]
em=agora.astimezone(BRT).isoformat(timespec="seconds")
for nome,l in (("saude_fib",FIB),("saude_atl",ATL)):
    json.dump({"saude":{"em":em,"itens":l},"atualizado":em},open(f"{P}/{nome}.json","w"),ensure_ascii=False,indent=1)
def ant(path):
    try: d=json.load(open(path))
    except FileNotFoundError: return {}
    d=d.get("data",d)
    return {i["id"]:i for i in (d.get("saude") or {}).get("itens",[])}
ap=ant(P+"/pro/conteudo/saude.json"); aa=ant(P+"/atelie/automacoes/saude.json")
RUIM={"falha","pausada","atrasada"}
prob=[];volta=[]
for i in itens:
    a=(aa.get(i["id"]) or ap.get(i["id"])) if i["grupo"]=="Ateliê" else ap.get(i["id"])
    ea=a["estado"] if a else None
    if i["estado"] in RUIM and ea!=i["estado"]: prob.append((i["nome"],i["estado"],ea,i["grupo"]))
    if i["estado"]=="ok" and ea in RUIM: volta.append((i["nome"],ea,i["grupo"]))
    if a and a.get("quando")!=i["quando"]: print("quando mudou:",i["nome"],"|",a.get("quando"),"->",i["quando"])
print("agora",em,"total",len(ts),"itens",len(itens),"FIB",len(FIB),"ATL",len(ATL))
for i in itens: print(f'{i["estado"]:9} {i["grupo"][:3]} mac={int(i["mac"])} {i["nome"]} | {i["quando"]}')
print("anteriores pro",len(ap),"atelie",len(aa))
print("PROBLEMAS",prob); print("VOLTOU",volta)
from collections import Counter
c=Counter(i["estado"] for i in itens)
print(c, "aten",sum(c[x] for x in RUIM))
