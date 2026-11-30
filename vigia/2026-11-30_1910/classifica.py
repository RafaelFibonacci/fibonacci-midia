import json,glob,re
from datetime import datetime,timezone,timedelta
BRT=timezone(timedelta(hours=-3))
agora=datetime.now(timezone.utc)
def p(s):
    if not s: return None
    s=s.replace('Z','+00:00')
    s=re.sub(r'\.(\d{6})\d*',r'.\1',s)
    return datetime.fromisoformat(s)
ts=[]
for f in sorted(glob.glob('pag_*.json'),key=lambda x:int(re.findall(r'\d+',x)[-1])):
    ts+=json.load(open(f))
ids=[t['id'] for t in ts]; assert len(ids)==len(set(ids))
print('lidas',len(ts))
DS={'0':'domingo','1':'segunda','2':'terça','3':'quarta','4':'quinta','5':'sexta','6':'sábado','7':'domingo'}
def hm(h,m): return f"{int(h)}h"+(f"{int(m):02d}" if int(m) else "")
def lista(xs): return xs[0] if len(xs)==1 else ", ".join(xs[:-1])+" e "+xs[-1]
def quando(c):
    c=re.sub(r'^CRON_TZ=\S+\s+','',c); m,h,dom,mon,dow=c.split()
    # dias
    if dom!='*':
        partes=[]
        for x in dom.split(','):
            partes.append(x.replace('-',' a '))
        d=("Dia " if (len(partes)==1 and ' a ' not in partes[0]) else "Dias ")+lista(partes)
        pre=d+", "; suf=""
    elif dow=='*': pre="Todo dia "; suf=""; d=None
    elif dow=='1-5': pre="De segunda a sexta, "; suf=", de segunda a sexta"; d=None
    else:
        nomes=[DS[x] for x in dow.split(',')]
        pre=lista(nomes).capitalize()+", "; suf=", "+lista(nomes)
    if '-' in h:
        a,b=h.split('-')
        base=f"De hora em hora, das {hm(a,m)} às {hm(b,m)}"
        if dom!='*': return base+", "+pre.rstrip(', ').lower().replace('dias','nos dias').replace('dia ','no dia ')
        return base+(suf if dow!='*' else "")
    hs=[hm(x,m) for x in h.split(',')]
    return pre+"às "+lista(hs)
MOT_MAC="O Mac está fora do ar. Ligue o Mac e deixe o app Claude aberto; a tarefa volta sozinha."
itens=[]
for t in ts:
    if t['name'].startswith('Vigia das Automações'): continue
    if not t.get('cron_expression'): continue
    lr=t.get('last_run'); sr=t.get('suspension_reason') or ''
    nx=p(t.get('next_run_at')); mot=None
    if not t['enabled'] and sr:
        est='pausada'; mot=MOT_MAC if sr=='device_absent' else f"Pausada pelo sistema ({sr}). Peça ao Claude para conferir."
    elif not t['enabled']: est='desligada'
    elif lr and not (lr['status'].endswith('SUCCEEDED') or lr['status'].endswith('RUNNING')):
        est='falha'; mot="A última rodada terminou com erro. Peça ao Claude para conferir."
    elif nx and nx < agora-timedelta(minutes=45):
        est='atrasada'; mot="A rodada prevista não aconteceu. Peça ao Claude para conferir."
    elif not lr and not t.get('last_fired_at'): est='nunca'
    else: est='ok'
    it={"id":t['id'],"nome":t['name'],"grupo":"Ateliê" if t['name'].startswith('Ateliê') else "Fibonacci","estado":est}
    if mot: it["motivo"]=mot
    it["ultima"]=(lr or {}).get('fired_at') or t.get('last_fired_at')
    it["proxima"]=t.get('next_run_at') or None
    it["quando"]=quando(t['cron_expression']); it["mac"]=bool(t['mac'])
    itens.append(it)
ant={}
dp=json.load(open('pro/conteudo/saude.json')); da=json.load(open('atelie/automacoes/saude.json'))
antq={}
for i in dp['saude']['itens']: ant[i['id']]=i['estado']; antq[i['id']]=i.get('quando')
for i in da['saude']['itens']: ant[i['id']]=i['estado']; antq[i['id']]=i.get('quando')
for it in itens:
    if antq.get(it['id']) and antq[it['id']]!=it['quando']: print('QUANDO difere:',it['nome'],'|',antq[it['id']],'|',it['quando'])
FIB=[i for i in itens if i['grupo']=='Fibonacci']; ATL=[i for i in itens if i['grupo']=='Ateliê']
now=datetime.now(BRT).replace(microsecond=0).isoformat()
json.dump({"saude":{"em":now,"itens":FIB},"atualizado":now},open('saude_fib.json','w'),ensure_ascii=False,indent=1)
json.dump({"saude":{"em":now,"itens":ATL},"atualizado":now},open('saude_atl.json','w'),ensure_ascii=False,indent=1)
RUIM={'falha','pausada','atrasada'}
for it in itens:
    a=ant.get(it['id']); e=it['estado']
    tag=''
    if e in RUIM and a!=e: tag='PROBLEMA'
    elif e=='ok' and a in RUIM: tag='VOLTOU'
    if tag or a!=e: print(tag or 'mudou', '|', it['nome'],'|',a,'->',e)
print('sumiram:',[k for k in ant if k not in {i['id'] for i in itens}])
from collections import Counter
print(Counter(i['estado'] for i in itens), 'FIB',len(FIB),'ATL',len(ATL), now)
txt=open('saude_fib.json').read()+open('saude_atl.json').read()
print('travessao' , ('—' in txt) or ('–' in txt))
