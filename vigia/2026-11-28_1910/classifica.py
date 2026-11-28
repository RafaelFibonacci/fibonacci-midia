import json,glob,sys
from datetime import datetime,timezone,timedelta
P=sys.argv[1]
SP=timezone(timedelta(hours=-3))
agora=datetime.now(timezone.utc)
def dt(s):
    if not s: return None
    s=s.replace('Z','+00:00')
    import re
    m=re.match(r'(.*T\d\d:\d\d:\d\d)(\.\d+)?(.*)',s)
    frac=(m.group(2) or '')[:7]
    return datetime.fromisoformat(m.group(1)+frac+m.group(3))
def hm(h,m): return f"{h}h{m:02d}" if m else f"{h}h"
DOW={'0':'domingo','1':'segunda','2':'terça','3':'quarta','4':'quinta','5':'sexta','6':'sábado','7':'domingo'}
def junta(l): return l[0] if len(l)==1 else ', '.join(l[:-1])+' e '+l[-1]
def quando(c):
    c=c.split(' ',1)[1] if c.startswith('CRON_TZ=') else c
    mi,ho,dom,mon,dow=c.split()
    mi=int(mi)
    # dias
    if dom!='*':
        parts=[]
        for p in dom.split(','):
            parts.append(p.replace('-',' a '))
        d=('Dia ' if (len(parts)==1 and ' a ' not in parts[0]) else 'Dias ')+junta(parts)
    elif dow=='*': d='Todo dia'
    elif dow=='1-5': d='De segunda a sexta'
    else: d=junta([DOW[x] for x in dow.split(',')]).capitalize()
    # horas
    if '-' in ho and ',' not in ho:
        a,b=map(int,ho.split('-'))
        h=f"de hora em hora, das {hm(a,mi)} às {hm(b,mi)}"
        if d=='Todo dia': return h[0].upper()+h[1:]
        if d=='De segunda a sexta': return h[0].upper()+h[1:]+', de segunda a sexta'
        return f"{d}, {h}"
    hs=[hm(int(x),mi) for x in ho.split(',')]
    h='às '+junta(hs)
    if d=='Todo dia': return f"Todo dia {h}"
    return f"{d}, {h}"
tot=[]
for f in sorted(glob.glob(P+'/pag_*.json'),key=lambda s:int(s.rsplit('_',1)[1].split('.')[0])):
    tot+=json.load(open(f))
itens=[]
for x in tot:
    if (x.get('name') or '').startswith('Vigia das Automações'): continue
    if not x.get('cron_expression'): continue
    lr=x.get('last_run'); sr=x.get('suspension_reason') or ''
    en=bool(x.get('enabled')); nx=dt(x.get('next_run_at'))
    motivo=None
    if not en and sr:
        est='pausada'
        motivo=("O Mac está fora do ar. Ligue o Mac e deixe o app Claude aberto; a tarefa volta sozinha." if sr=='device_absent'
                else f"Pausada pelo sistema ({sr}). Peça ao Claude para conferir.")
    elif not en: est='desligada'
    elif lr and not (lr['status'].endswith('SUCCEEDED') or lr['status'].endswith('RUNNING')):
        est='falha'; motivo="A última rodada terminou com erro. Peça ao Claude para conferir."
    elif en and nx and nx < agora-timedelta(minutes=45):
        est='atrasada'; motivo="A rodada prevista não aconteceu. Peça ao Claude para conferir."
    elif en and not lr and not x.get('last_fired_at'): est='nunca'
    else: est='ok'
    it={"id":x['id'],"nome":x['name'],"grupo":"Ateliê" if x['name'].startswith('Ateliê') else "Fibonacci","estado":est}
    if motivo: it["motivo"]=motivo
    it["ultima"]=(lr or {}).get('fired_at') or x.get('last_fired_at') or None
    it["proxima"]=x.get('next_run_at') or None
    it["quando"]=quando(x['cron_expression'])
    it["mac"]=bool(x.get('mac'))
    itens.append(it)
em=agora.astimezone(SP).isoformat(timespec='seconds')
FIB=[i for i in itens if i['grupo']=='Fibonacci']; ATL=[i for i in itens if i['grupo']=='Ateliê']
json.dump({"saude":{"em":em,"itens":FIB},"atualizado":em},open(P+'/saude_fib.json','w'),ensure_ascii=False,indent=1)
json.dump({"saude":{"em":em,"itens":ATL},"atualizado":em},open(P+'/saude_atl.json','w'),ensure_ascii=False,indent=1)
# anteriores
def ant(f):
    try: d=json.load(open(f))
    except Exception as e: return None
    d=d.get('data',d)
    return {i['id']:i for i in (d.get('saude') or {}).get('itens',[])}
pf=ant(P+'/pro/conteudo/saude.json'); pa=ant(P+'/atelie/automacoes/saude.json')
print('anteriores fib',None if pf is None else len(pf),'atl',None if pa is None else len(pa),'| agora',em,'| FIB',len(FIB),'ATL',len(ATL))
RUIM={'falha','pausada','atrasada'}
prob=[];volta=[]
for i in itens:
    a=None
    if i['grupo']=='Ateliê': a=(pa or {}).get(i['id']) or (pf or {}).get(i['id'])
    else: a=(pf or {}).get(i['id'])
    ae=a['estado'] if a else None
    qd='' if not a or a.get('quando')==i['quando'] else f"  [quando antes: {a.get('quando')}]"
    print(f"{i['grupo'][:3]} {i['estado']:9} ant={ae!s:9} mac={int(i['mac'])} {i['nome']} | {i['quando']}{qd}")
    if i['estado'] in RUIM and ae!=i['estado']: prob.append(i)
    if i['estado']=='ok' and ae in RUIM: volta.append(i)
ids={i['id'] for i in itens}
for src,nm in ((pf,'fib'),(pa,'atl')):
    for k,v in (src or {}).items():
        if k not in ids: print('sumiu de',nm,':',v.get('nome'),v.get('estado'))
print('PROBLEMA:',[(i['nome'],i['estado']) for i in prob])
print('VOLTOU:',[i['nome'] for i in volta])
c=lambda L,s:sum(1 for i in L if i['estado'] in s)
print(f"ok={c(itens,{'ok','nunca'})} (nunca={c(itens,{'nunca'})}) atencao={c(itens,RUIM)} desligadas={c(itens,{'desligada'})}")
