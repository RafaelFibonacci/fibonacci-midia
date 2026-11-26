import json,glob,re
from datetime import datetime,timezone,timedelta
BRT=timezone(timedelta(hours=-3))
agora=datetime.now(timezone.utc)
def dt(s):
    if not s: return None
    s=re.sub(r'\.(\d{6})\d*','.\\1',s.replace('Z','+00:00'))
    return datetime.fromisoformat(s)
ts=[]
for i in range(1,17):
    ts+=json.load(open(f'pag_{i}.json'))
assert len({t['id'] for t in ts})==len(ts)
ts=[t for t in ts if t.get('cron_expression') and not t['name'].startswith('Vigia das Automações')]
DS={0:'domingo',1:'segunda',2:'terça',3:'quarta',4:'quinta',5:'sexta',6:'sábado',7:'domingo'}
def hm(h,m): return f"{h}h" if m==0 else f"{h}h{m:02d}"
def lista(xs):
    return xs[0] if len(xs)==1 else ', '.join(xs[:-1])+' e '+xs[-1]
def quando(cron):
    c=cron.split()
    if c[0].startswith('CRON_TZ='): c=c[1:]
    mi,ho,dom,mon,dow=c; m=int(mi)
    # dias
    if dom!='*':
        parts=[]
        for p in dom.split(','):
            parts.append(p.replace('-',' a '))
        n=len(dom.split(','))
        dias=('Dia ' if (n==1 and '-' not in dom) else 'Dias ')+lista(parts)
    elif dow=='*': dias='Todo dia'
    elif dow=='1-5': dias='Dias úteis'
    else: dias=lista([DS[int(x)] for x in dow.split(',')]).capitalize()
    if '-' in ho:
        a,b=map(int,ho.split('-'))
        horas=f"de hora em hora, das {hm(a,m)} às {hm(b,m)}"
        if dias=='Todo dia': return horas[0].upper()+horas[1:]
        return f"{dias}, {horas}"
    hs=[hm(int(h),m) for h in ho.split(',')]
    if dias=='Todo dia' and len(hs)==1: return f"Todo dia às {hs[0]}"
    return f"{dias}, às {lista(hs)}"
itens=[]
for t in ts:
    lr=t.get('last_run'); sr=t.get('suspension_reason') or ''
    nx=dt(t.get('next_run_at')); mot=None
    if not t['enabled'] and sr:
        est='pausada'
        mot=("O Mac está fora do ar. Ligue o Mac e deixe o app Claude aberto; a tarefa volta sozinha." if sr=='device_absent'
             else f"Pausada pelo sistema ({sr}). Peça ao Claude para conferir.")
    elif not t['enabled']: est='desligada'
    elif lr and lr.get('status') and not (lr['status'].endswith('SUCCEEDED') or lr['status'].endswith('RUNNING')):
        est='falha'; mot="A última rodada terminou com erro. Peça ao Claude para conferir."
    elif nx and nx < agora-timedelta(minutes=45):
        est='atrasada'; mot="A rodada prevista não aconteceu. Peça ao Claude para conferir."
    elif not lr and not t.get('last_fired_at'): est='nunca'
    else: est='ok'
    it={'id':t['id'],'nome':t['name'],'grupo':'Ateliê' if t['name'].startswith('Ateliê') else 'Fibonacci','estado':est}
    if mot: it['motivo']=mot
    it['ultima']=(lr or {}).get('fired_at') or t.get('last_fired_at')
    it['proxima']=t.get('next_run_at') or None
    it['quando']=quando(t['cron_expression']); it['mac']=bool(t.get('mac'))
    itens.append(it)
iso=agora.astimezone(BRT).isoformat(timespec='seconds')
json.dump({'saude':{'em':iso,'itens':itens},'atualizado':iso},open('saude.json','w'),ensure_ascii=False,indent=1)
ant={i['id']:i for i in json.load(open('pro/conteudo/saude.json'))['saude']['itens']}
RUIM={'falha','pausada','atrasada'}
print('agora',iso,'| tarefas',len(itens),'| antes',len(ant))
for i in itens:
    a=ant.get(i['id'])
    ea=a['estado'] if a else None
    flag=''
    if i['estado'] in RUIM and ea!=i['estado']: flag='PROBLEMA'
    elif ea in RUIM and i['estado']=='ok': flag='VOLTOU'
    elif ea!=i['estado']: flag='mudou'
    if flag or (a and a['quando']!=i['quando']) or (a and a.get('mac')!=i['mac']):
        print(flag,'|',i['nome'],'|',ea,'->',i['estado'],'|',i.get('motivo',''),'| quando:',(a or {}).get('quando'),'=>',i['quando'],'| mac',(a or {}).get('mac'),i['mac'])
print('sumiram:',[ant[k]['nome'] for k in ant if k not in {i['id'] for i in itens}])
from collections import Counter
print(Counter(i['estado'] for i in itens))
txt=open('saude.json').read(); print('travessao' , ('—' in txt) or ('–' in txt))
