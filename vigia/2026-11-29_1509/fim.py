import json,glob,re
from datetime import datetime,timezone,timedelta
S="ROUTINE_RUN_STATUS_SUCCEEDED"; T="CRON_TZ=America/Sao_Paulo "
def it(id,name,cron,en,nx,lf,lr=None,susp="",mac=False):
    return {"id":id,"name":name,"cron_expression":T+cron,"enabled":en,"next_run_at":nx,"last_fired_at":lf,"suspension_reason":susp,"ended_reason":"","last_run":({"status":S,"fired_at":lr[0],"finished_at":lr[1]} if lr else None),"mac":mac}
P={
10:[it("trig_01UNuFoXyEzGVEZLAuA5WyhA","Diretor de Performance","13 6 * * 1-5",True,"2026-11-30T09:13:00Z","2026-11-27T09:13:39.635522Z",("2026-11-27T09:13:39.616001Z","2026-11-27T09:15:51.505633Z")),
    it("trig_013GtYuq1yKGpKG4gfB9rUCe","Diretor de Copy","47 7-17 * * 1-5",False,"2026-11-02T10:47:00Z",None)],
11:[it("trig_01EQU2VNXnjrwteCf3gNVHGi","Diretor de Arte (antigo, sem Google Drive)","37 7-18 * * 1-5",False,"2026-11-04T10:37:00Z","2026-11-03T23:15:24.536605Z",("2026-11-03T23:15:24.514939Z","2026-11-03T23:21:44.067752Z"))],
12:[it("trig_013qDfgkWgwuFv1RTh11W6a3","Radar de Conteúdo: alertas de última hora (Marketing do Pro)","40 12,17 * * 1-5",True,"2026-11-30T15:40:00Z","2026-11-27T20:40:18.435511Z")],
13:[it("trig_01R572WnfX9BA92CPRjGAoqv","Radar de Conteúdo: varredura da manhã (Marketing do Pro)","40 6 * * 1-5",True,"2026-11-30T09:40:00Z","2026-11-27T09:40:28.918672Z")],
14:[it("trig_01UqCZuVdFzqJAUtbHA5mEdp","Agente semanal de conteúdo (Marketing do Pro)","51 6 * * 1",True,"2026-11-30T09:51:00Z","2026-11-23T09:51:34.104626Z"),
    it("trig_016xEPhd63KcZkpjWHarDZab","Painel comercial RD Station (Visão do CEO)","20 10,12,14,16,18 * * *",True,"2026-11-29T19:20:00Z","2026-11-29T17:20:53.421045Z"),
    it("trig_018RkBPSAT1u23qY1RevifpD","Verificação dos relatórios HS (alertas do Fibonacci Pro)","20 10,12,16 * * 1-5",True,"2026-11-30T13:20:00Z","2026-11-27T19:20:15.477892Z",("2026-11-27T19:20:15.460333Z","2026-11-27T19:21:35.667958Z"))],
15:[it("trig_019kZBqKCTE9ygBqgVGUDrky","Agenda diária de retornos de cobrança (8h50)","50 8 * * 1-5",True,"2026-11-30T11:50:00Z","2026-11-27T11:51:15.924468Z",("2026-11-27T11:51:15.907066Z","2026-11-27T11:51:39.264704Z")),
    it("trig_014rBkBwVMMbz8jbRZWbt2Lc","Reserva: Relatório 3 de inadimplentes (dia 5/6)","5 16 5-9 * *",True,"2026-12-05T19:05:00Z","2026-11-09T19:05:09.984174Z",("2026-11-09T19:05:09.970760Z","2026-11-09T19:05:20.209454Z")),
    it("trig_015m1N5ukFCxmw6h3BdWeurD","Reserva: relatório de inadimplentes HS (R1 e R2)","5 16 11-20 * *",True,"2026-12-11T19:05:00Z","2026-11-20T19:05:42.743552Z",("2026-11-20T19:05:42.721969Z","2026-11-20T19:06:01.740329Z")),
    it("trig_018RA4weurk8AdwEzugUZ1hk","Lembrete mensal: relatório de cancelados HS","10 9 13 * *",False,"2026-11-13T12:10:00Z",None)],
16:[it("trig_015jBNUM11edNYmurZFXD25x","Relatório quinzenal de reativação de cancelados","45 8 1,16 * *",True,"2026-12-01T11:45:00Z","2026-11-16T11:45:29.977129Z",("2026-11-16T11:45:29.962201Z","2026-11-16T11:48:30.552611Z"))],
}
for n,p in P.items(): json.dump(p,open(f"pag_{n}.json","w"),ensure_ascii=False,indent=1)
ts=[]
for n in range(1,17): ts+=json.load(open(f"pag_{n}.json"))
assert len({t["id"] for t in ts})==len(ts)
BRT=timezone(timedelta(hours=-3)); agora=datetime.now(timezone.utc)
def dt(s):
    if not s: return None
    s=re.sub(r"\.(\d{6})\d*","\\.\\1".replace("\\.","."),s.replace("Z","+00:00")); return datetime.fromisoformat(s)
DS=["domingo","segunda","terça","quarta","quinta","sexta","sábado","domingo"]
def lista(xs):
    return xs[0] if len(xs)==1 else ", ".join(xs[:-1])+" e "+xs[-1]
def hm(h,m): return f"{h}h"+(f"{m:02d}" if m else "")
def quando(c):
    c=c.split(" ",1)[1] if c.startswith("CRON_TZ=") else c
    mi,ho,dm,mo,dw=c.split(); m=int(mi)
    rng=re.fullmatch(r"(\d+)-(\d+)",ho)
    if rng: horas=f"de hora em hora, das {hm(int(rng[1]),m)} às {hm(int(rng[2]),m)}"
    else: horas="às "+lista([hm(int(h),m) for h in ho.split(",")])
    if dm!="*":
        ps=[]
        for p in dm.split(","):
            a=p.split("-"); ps.append(f"{a[0]} a {a[1]}" if len(a)==2 else a[0])
        dias=("Dia " if (len(ps)==1 and "a" not in ps[0]) else "Dias ")+lista(ps)
        return dias+", "+horas
    if dw!="*":
        if dw=="1-5": d="de segunda a sexta"
        else: d=lista([DS[int(x)] for x in dw.split(",")])
        if rng: return (horas+", "+d).capitalize() if False else horas[0].upper()+horas[1:]+", "+d
        return d[0].upper()+d[1:]+", "+horas
    if rng: return horas[0].upper()+horas[1:]
    return "Todo dia "+horas
FIB=[];ATL=[]
for t in ts:
    if t["name"].startswith("Vigia das Automações") or not t.get("cron_expression"): continue
    lr=t.get("last_run"); mot=None; sr=t.get("suspension_reason") or ""
    nx=dt(t.get("next_run_at"))
    if not t["enabled"] and sr:
        e="pausada"; mot="O Mac está fora do ar. Ligue o Mac e deixe o app Claude aberto; a tarefa volta sozinha." if sr=="device_absent" else f"Pausada pelo sistema ({sr}). Peça ao Claude para conferir."
    elif not t["enabled"]: e="desligada"
    elif lr and not (lr["status"].endswith("SUCCEEDED") or lr["status"].endswith("RUNNING")):
        e="falha"; mot="A última rodada terminou com erro. Peça ao Claude para conferir."
    elif nx and nx<agora-timedelta(minutes=45):
        e="atrasada"; mot="A rodada prevista não aconteceu. Peça ao Claude para conferir."
    elif not lr and not t.get("last_fired_at"): e="nunca"
    else: e="ok"
    g="Ateliê" if t["name"].startswith("Ateliê") else "Fibonacci"
    i={"id":t["id"],"nome":t["name"],"grupo":g,"estado":e}
    if mot: i["motivo"]=mot
    i.update({"ultima":(lr or {}).get("fired_at") or t.get("last_fired_at"),"proxima":t.get("next_run_at") or None,"quando":quando(t["cron_expression"]),"mac":bool(t["mac"])})
    (ATL if g=="Ateliê" else FIB).append(i)
pf=json.load(open("pro/conteudo/saude.json")); pa=json.load(open("atelie/automacoes/saude.json"))
af={x["id"]:x for x in pf["saude"]["itens"]}; aa={x["id"]:x for x in pa["saude"]["itens"]}
em=agora.astimezone(BRT).isoformat(timespec="seconds")
json.dump({"saude":{"em":em,"itens":FIB},"atualizado":em},open("saude_fib.json","w"),ensure_ascii=False,indent=1)
json.dump({"saude":{"em":em,"itens":ATL},"atualizado":em},open("saude_atl.json","w"),ensure_ascii=False,indent=1)
RU={"falha","pausada","atrasada"}; prob=[];volta=[]
for i in FIB+ATL:
    ant=(aa.get(i["id"]) if i["grupo"]=="Ateliê" else None) or af.get(i["id"])
    a=ant["estado"] if ant else None
    if ant and ant.get("quando")!=i["quando"]: print("QUANDO difere:",i["nome"],"|",ant.get("quando"),"|",i["quando"])
    if i["estado"] in RU and a!=i["estado"]: prob.append((i["nome"],a,i["estado"]))
    if i["estado"]=="ok" and a in RU: volta.append(i["nome"])
    if a!=i["estado"]: print("MUDOU:",i["nome"],a,"->",i["estado"])
print("agora",em,"FIB",len(FIB),"ATL",len(ATL),"antes",len(af),len(aa))
print("sumiram:",[v["nome"] for k,v in {**af,**aa}.items() if k not in {i["id"] for i in FIB+ATL}])
print("prob",prob,"volta",volta)
from collections import Counter
print(Counter(i["estado"] for i in FIB),Counter(i["estado"] for i in ATL))
print("formato ant atualizado:",pf.get("atualizado"),"| ex.:",json.dumps(pf["saude"]["itens"][3],ensure_ascii=False))
