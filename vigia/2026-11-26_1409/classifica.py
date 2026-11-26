import json,glob,re,sys
from datetime import datetime,timezone,timedelta
P='/home/claude/fibonacci-midia/vigia/2026-11-26_1409'
BRT=timezone(timedelta(hours=-3))
agora=datetime.now(timezone.utc)
def dt(s):
    if not s: return None
    s=s.replace('Z','+00:00')
    m=re.match(r'(.*\.\d{6})\d*(\+.*)',s)
    if m: s=m.group(1)+m.group(2)
    return datetime.fromisoformat(s)
ts=[]
for f in sorted(glob.glob(P+'/pag_*.json'),key=lambda x:int(re.search(r'pag_(\d+)',x).group(1))):
    ts+=json.load(open(f))
ids=[t['id'] for t in ts]; assert len(ids)==len(set(ids)),'duplicado'
def hm(h,m): return f"{h}h{m:02d}" if m else f"{h}h"
def lista(xs):
    xs=list(xs)
    return xs[0] if len(xs)==1 else ', '.join(xs[:-1])+' e '+xs[-1]
DIAS={0:'domingo',1:'segunda',2:'terça',3:'quarta',4:'quinta',5:'sexta',6:'sábado',7:'domingo'}
def quando(cron):
    c=cron.split(' ',1)[1] if cron.startswith('CRON_TZ=') else cron
    mi,ho,dom,mon,dow=c.split()
    assert mon=='*' and mi.isdigit(),cron
    mi=int(mi)
    # dias
    if dom=='*' and dow=='*': pref=None
    elif dom=='*':
        if dow=='1-5': pref='Dias úteis'
        else: pref=lista([DIAS[int(x)] for x in dow.split(',')]).capitalize()
    else:
        assert dow=='*',cron
        partes=[p.replace('-',' a ') for p in dom.split(',')]
        so_um=len(partes)==1 and ' a ' not in partes[0]
        pref=('Dia ' if so_um else 'Dias ')+lista(partes)
    # horas
    if '-' in ho:
        a,b=map(int,ho.split('-'))
        hs=f"de hora em hora, das {hm(a,mi)} às {hm(b,mi)}"
        return (pref+', '+hs) if pref else hs.capitalize()
    hs=lista([hm(int(h),mi) for h in ho.split(',')])
    if pref is None:
        return f"Todo dia às {hs}" if ',' not in ho else f"Todo dia, às {hs}"
    return f"{pref}, às {hs}"
itens=[]
for t in ts:
    if t['name'].startswith('Vigia das Automações') or not t.get('cron_expression'): continue
    lr=t.get('last_run'); sr=t.get('suspension_reason') or ''
    nx=dt(t.get('next_run_at')); motivo=None
    if not t['enabled'] and sr:
        e='pausada'
        motivo=("O Mac está fora do ar. Ligue o Mac e deixe o app Claude aberto; a tarefa volta sozinha." if sr=='device_absent'
                else f"Pausada pelo sistema ({sr}). Peça ao Claude para conferir.")
    elif not t['enabled']: e='desligada'
    elif lr and not (lr['status'].endswith('SUCCEEDED') or lr['status'].endswith('RUNNING')):
        e='falha'; motivo="A última rodada terminou com erro. Peça ao Claude para conferir."
    elif nx and nx < agora-timedelta(minutes=45):
        e='atrasada'; motivo="A rodada prevista não aconteceu. Peça ao Claude para conferir."
    elif not lr and not t.get('last_fired_at'): e='nunca'
    else: e='ok'
    it={"id":t['id'],"nome":t['name'],"grupo":"Ateliê" if t['name'].startswith('Ateliê') else "Fibonacci","estado":e}
    if motivo: it["motivo"]=motivo
    it["ultima"]=(lr or {}).get('fired_at') or t.get('last_fired_at')
    it["proxima"]=t.get('next_run_at') or None
    it["quando"]=quando(t['cron_expression']); it["mac"]=bool(t['mac'])
    itens.append(it)
ant=json.load(open(P+'/pro/conteudo/saude.json'))['saude']['itens']
A={i['id']:i for i in ant}
RUIM={'falha','pausada','atrasada'}
prob=[i for i in itens if i['estado'] in RUIM and A.get(i['id'],{}).get('estado')!=i['estado']]
volta=[i for i in itens if i['estado']=='ok' and A.get(i['id'],{}).get('estado') in RUIM]
ag=agora.astimezone(BRT).replace(microsecond=0).isoformat()
json.dump({"saude":{"em":ag,"itens":itens},"atualizado":ag},open(P+'/saude.json','w'),ensure_ascii=False,indent=1)
print('agora',ag,'| tarefas',len(itens),'| antes',len(ant))
for i in itens:
    a=A.get(i['id'])
    dq='' if not a or a.get('quando')==i['quando'] else f"  [quando antes: {a.get('quando')}]"
    dm='' if not a or a.get('mac')==i['mac'] else f"  [mac antes: {a.get('mac')}]"
    print(f"{i['estado']:9} <- {(a or {}).get('estado','NOVA'):9} | {i['nome']} | {i['quando']}{dq}{dm}")
print('sumiram:',[A[k]['nome'] for k in A if k not in {i['id'] for i in itens}])
print('PROBLEMA:',[(i['nome'],i['estado']) for i in prob]); print('VOLTA:',[i['nome'] for i in volta])
from collections import Counter; print(Counter(i['estado'] for i in itens))
print('exemplo anterior:',json.dumps(ant[0],ensure_ascii=False))
txt=open(P+'/saude.json').read(); assert '—' not in txt and '–' not in txt
