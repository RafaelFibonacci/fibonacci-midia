import json,glob,re
from datetime import datetime,timezone,timedelta
P="/home/claude/fibonacci-midia/vigia/2026-12-02_1510"
T=[]
for f in sorted(glob.glob(P+"/pag_*.json")): T+=json.load(open(f))
ids=[t["id"] for t in T]; assert len(ids)==len(set(ids))
T=[t for t in T if t.get("cron_expression") and not t["name"].startswith("Vigia das Automações")]
BR=timezone(timedelta(hours=-3))
agora=datetime.now(timezone.utc)
def dt(s):
    return datetime.fromisoformat(s.replace("Z","+00:00")) if s else None
def hh(h,m): return f"{h}h{m:02d}" if m else f"{h}h"
def lista(xs): return xs[0] if len(xs)==1 else ", ".join(xs[:-1])+" e "+xs[-1]
DS={"0":"domingo","1":"segunda","2":"terça","3":"quarta","4":"quinta","5":"sexta","6":"sábado","7":"domingo"}
def quando(c):
    c=re.sub(r"^CRON_TZ=\S+\s+","",c); mi,h,dom,mon,dow=c.split(); mi=int(mi)
    if dow=="*" and dom=="*": dia="todo dia"
    elif dow=="1-5": dia="de segunda a sexta"
    elif dow!="*": dia=lista([DS[x] for x in dow.split(",")])
    else:
        ps=[]
        for p in dom.split(","):
            ps.append(p.replace("-"," a "))
        dia=("dias " if ("-" in dom or "," in dom) else "dia ")+lista(ps)
    if "-" in h:
        a,b=map(int,h.split("-"))
        base="de hora em hora, das %s às %s"%(hh(a,mi),hh(b,mi))
        s=base if dia=="todo dia" else base+", "+(dia)
    else:
        hs=lista([hh(int(x),mi) for x in h.split(",")])
        s=("%s às %s" if dia=="todo dia" else "%s, às %s")%(dia,hs)
    return s[0].upper()+s[1:]
FIB=[];ATL=[]
for t in T:
    lr=t.get("last_run"); st=(lr or {}).get("status") or ""; nx=dt(t.get("next_run_at")); mot=None
    if not t["enabled"] and t.get("suspension_reason"):
        e="pausada"; m=t["suspension_reason"]
        mot="O Mac está fora do ar. Ligue o Mac e deixe o app Claude aberto; a tarefa volta sozinha." if m=="device_absent" else f"Pausada pelo sistema ({m}). Peça ao Claude para conferir."
    elif not t["enabled"]: e="desligada"
    elif lr and not (st.endswith("SUCCEEDED") or st.endswith("RUNNING")):
        e="falha"; mot="A última rodada terminou com erro. Peça ao Claude para conferir."
    elif nx and nx<agora-timedelta(minutes=45):
        e="atrasada"; mot="A rodada prevista não aconteceu. Peça ao Claude para conferir."
    elif not lr and not t.get("last_fired_at"): e="nunca"
    else: e="ok"
    it={"id":t["id"],"nome":t["name"],"grupo":"Ateliê" if t["name"].startswith("Ateliê") else "Fibonacci","estado":e}
    if mot: it["motivo"]=mot
    it.update({"ultima":(lr or {}).get("fired_at") or t.get("last_fired_at") or None,"proxima":t.get("next_run_at") or None,"quando":quando(t["cron_expression"]),"mac":bool(t["mac"])})
    (ATL if it["grupo"]=="Ateliê" else FIB).append(it)
def ant(f):
    try: d=json.load(open(f))
    except Exception: return {}
    d=d.get("data",d)
    return {i["id"]:i for i in (d.get("saude") or {}).get("itens",[])}
pf=ant(P+"/pro/conteudo/saude.json"); pa=ant(P+"/atelie/automacoes/saude.json")
em=agora.astimezone(BR).isoformat(timespec="seconds")
for n,l in (("fib",FIB),("atl",ATL)):
    json.dump({"saude":{"em":em,"itens":l},"atualizado":em},open(f"{P}/saude_{n}.json","w"),ensure_ascii=False,indent=1)
RU=("falha","pausada","atrasada")
for it in FIB+ATL:
    a=(pa.get(it["id"]) if it["grupo"]=="Ateliê" else None) or pf.get(it["id"])
    ae=a["estado"] if a else None
    flag=""
    if it["estado"] in RU and ae!=it["estado"]: flag="PROBLEMA"
    if it["estado"]=="ok" and ae in RU: flag="VOLTOU"
    qd="" if not a or a.get("quando")==it["quando"] else f"  [quando antes: {a.get('quando')}]"
    print(f"{it['grupo'][:3]} {it['estado']:9} ant={ae} {flag:8} {it['nome'][:45]:45} | {it['quando']}{qd}")
print("sumidos:",[v["nome"] for k,v in {**pf,**pa}.items() if k not in {i['id'] for i in FIB+ATL}])
c=lambda e:sum(1 for i in FIB+ATL if i["estado"] in e)
print(em,f"Vigia: {c(('ok','nunca'))} em dia, {c(RU)} pedem atenção, {c(('desligada',))} desligadas (Fibonacci {len(FIB)}, Ateliê {len(ATL)}).", "nunca=",c(('nunca',)))
