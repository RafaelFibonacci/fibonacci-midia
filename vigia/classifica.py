import json,glob,sys,re,os
from datetime import datetime,timezone,timedelta
P=sys.argv[1]
SP=timezone(timedelta(hours=-3))
agora=datetime.now(SP).replace(microsecond=0)
def dt(s):
    if not s: return None
    s=s.replace('Z','+00:00')
    m=re.match(r'(.*T\d\d:\d\d:\d\d)(\.\d+)?(.*)',s)
    return datetime.fromisoformat(m.group(1)+(m.group(3) or '+00:00'))
def hm(h,m): return f"{h}h{m:02d}" if m else f"{h}h"
def lista(xs): return xs[0] if len(xs)==1 else ", ".join(xs[:-1])+" e "+xs[-1]
DN={0:'domingo',1:'segunda',2:'terça',3:'quarta',4:'quinta',5:'sexta',6:'sábado',7:'domingo'}
def quando(cron):
    c=cron.split()
    if c[0].startswith('CRON_TZ='): c=c[1:]
    mi,ho,dom,mon,dow=c; mi=int(mi)
    # horas
    if re.fullmatch(r'\d+-\d+',ho):
        a,b=map(int,ho.split('-')); horas=('faixa',a,b)
    else: horas=('lista',[int(x) for x in ho.split(',')])
    # dias
    dias=None
    if dom!='*':
        parts=[]
        for p in dom.split(','):
            parts.append(p.replace('-',' a ') )
        dias=("Dia " if (len(parts)==1 and '-' not in dom) else "Dias ")+lista(parts)
    elif dow!='*':
        if re.fullmatch(r'\d-\d',dow):
            a,b=map(int,dow.split('-')); dias=f"de {DN[a]} a {DN[b]}"
        else:
            dias=lista([DN[int(x)] for x in dow.split(',')])
    if horas[0]=='faixa':
        s=f"De hora em hora, das {hm(horas[1],mi)} às {hm(horas[2],mi)}"
        if dias: s+=", "+(dias if dias.startswith('de ') else dias[0].lower()+dias[1:])
        return s
    hs=lista([hm(h,mi) for h in horas[1]])
    if not dias: return "Todo dia às "+hs
    return dias[0].upper()+dias[1:]+", às "+hs
itens=[]
for f in sorted(glob.glob(P+'/pag_*.json'),key=lambda x:int(re.search(r'pag_(\d+)',x).group(1))):
    for t in json.load(open(f)):
        if t['name'].startswith('Vigia das Automações') or not t.get('cron_expression'): continue
        lr=t.get('last_run'); sr=t.get('suspension_reason') or ''
        motivo=None
        nx=dt(t.get('next_run_at'))
        if not t['enabled'] and sr:
            estado='pausada'
            motivo=("O Mac está fora do ar. Ligue o Mac e deixe o app Claude aberto; a tarefa volta sozinha." if sr=='device_absent' else f"Pausada pelo sistema ({sr}). Peça ao Claude para conferir.")
        elif not t['enabled']: estado='desligada'
        elif lr and not (lr['status'].endswith('SUCCEEDED') or lr['status'].endswith('RUNNING')):
            estado='falha'; motivo="A última rodada terminou com erro. Peça ao Claude para conferir."
        elif nx and nx<agora-timedelta(minutes=45):
            estado='atrasada'; motivo="A rodada prevista não aconteceu. Peça ao Claude para conferir."
        elif not lr and not t.get('last_fired_at'): estado='nunca'
        else: estado='ok'
        it={"id":t['id'],"nome":t['name'],"grupo":"Ateliê" if t['name'].startswith('Ateliê') else "Fibonacci","estado":estado}
        if motivo: it['motivo']=motivo
        it['ultima']=(lr or {}).get('fired_at') or t.get('last_fired_at')
        it['proxima']=t.get('next_run_at') or None
        it['quando']=quando(t['cron_expression']); it['mac']=bool(t['mac'])
        itens.append(it)
ids=[i['id'] for i in itens]; assert len(ids)==len(set(ids))
# anteriores
ant={}
def le(f):
    for line in open(f):
        d=json.loads(line[line.find('{'):]); return d
TR='/root/.claude/projects/-home-claude-fibonacci-midia/8d205dc2-bcdc-5f73-abb9-53abecac9819/tool-results/'
fibd=le(TR+'mcp-claude-artifacts-blob-1798232980118-6mfslg.txt'); atld=le(TR+'mcp-claude-artifacts-blob-1798232980737-nq5eae.txt')
af={i['id']:i for i in fibd['data']['saude']['itens']}; aa={i['id']:i for i in atld['data']['saude']['itens']}
print('exemplo anterior:',json.dumps(fibd['data']['saude']['itens'][2],ensure_ascii=False)); print('chaves doc:',list(fibd['data'].keys()),fibd['data'].get('atualizado'))
prob=[];volta=[]
for i in itens:
    a=(aa.get(i['id']) or af.get(i['id'])) if i['grupo']=='Ateliê' else af.get(i['id'])
    pe=a['estado'] if a else None
    if a and a.get('quando')!=i['quando']: print('QUANDO difere:',i['nome'],'|',a.get('quando'),'->',i['quando'])
    if a and a.get('mac')!=i['mac']: print('MAC difere:',i['nome'],a.get('mac'),i['mac'])
    if pe!=i['estado']: print('MUDOU:',i['nome'],pe,'->',i['estado'])
    if i['estado'] in('falha','pausada','atrasada') and pe!=i['estado']: prob.append(i)
    if i['estado']=='ok' and pe in('falha','pausada','atrasada'): volta.append(i)
print('sumiram:',[v['nome'] for k,v in {**af,**aa}.items() if k not in ids])
FIB=[i for i in itens if i['grupo']=='Fibonacci']; ATL=[i for i in itens if i['grupo']=='Ateliê']
iso=agora.isoformat()
for nome,l in(('saude_fib.json',FIB),('saude_atl.json',ATL)):
    json.dump({"saude":{"em":iso,"itens":l},"atualizado":iso},open(P+'/'+nome,'w'),ensure_ascii=False,indent=1)
from collections import Counter
c=Counter(i['estado'] for i in itens)
print(iso,dict(c),'FIB',len(FIB),'ATL',len(ATL))
print('PROBLEMA:',[(i['nome'],i['estado']) for i in prob]); print('VOLTA:',[i['nome'] for i in volta])
