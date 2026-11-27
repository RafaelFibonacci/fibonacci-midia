import json
S="ROUTINE_RUN_STATUS_SUCCEEDED"; TZ="CRON_TZ=America/Sao_Paulo "
def T(id,name,cron,en,nxt,lf,susp,lr,mac):
    return {"id":id,"name":name,"cron_expression":TZ+cron,"enabled":en,"next_run_at":nxt,"last_fired_at":lf,"suspension_reason":susp,"ended_reason":"",
            "last_run":({"status":lr[0],"fired_at":lr[1],"finished_at":lr[2]} if lr else None),"mac":mac}
D="2026-11-"
pages={
1:[T("trig_01FjvHucRYRwySXqy2aESJmu","Vigia das Automações (Fibonacci Pro)","0 8-19 * * *",True,D+"27T22:09:15.793742Z",D+"27T21:10:01.969765Z","",("ROUTINE_RUN_STATUS_PENDING",D+"27T21:10:01.953225Z",None),False),
 T("trig_01TipbJMGKhBaL538zcXbB4m","Vendas semanais (GDI → Alocação)","35 11,15 * * 1",True,D+"30T14:35:00Z",D+"24T16:59:27.781703Z","",(S,D+"24T16:59:27.765121Z",D+"24T17:00:28.905188Z"),True),
 T("trig_01U9HYhJ3e3Y5BiJtAg8VH3H","Propostas → RD Station pelo Mac (Fibonacci Pro)","7 8-19 * * *",False,D+"27T22:07:00Z",D+"27T19:07:54.949367Z","device_absent",(S,D+"27T19:07:54.935215Z",D+"27T19:08:36.515212Z"),True),
 T("trig_01B4EZzgNp77DFp5yBd8YrYZ","Leitura do RD Station pelo Mac (Visão do CEO)","31 9-19 * * 1-5",False,D+"27T21:31:00Z",D+"27T18:31:34.208215Z","device_absent",(S,D+"27T18:31:34.194460Z",D+"27T18:38:32.583707Z"),True)],
2:[T("trig_01GXZtc1x4PKQTdoJ1eVG2Cx","Leitura do RD Station pelo navegador (Visão do CEO)","31 9-19 * * 1-5",False,D+"13T18:31:00Z",D+"13T17:53:26.769821Z","",(S,D+"13T17:53:26.745038Z",D+"13T17:53:41.022588Z"),True),
 T("trig_01NfEGuTD5KBuprKJFkUCn3y","Propostas → RD Station (Fibonacci Pro)","7 8-19 * * *",False,D+"13T18:07:00Z",None,"",None,True),
 T("trig_018gfbk7JTKaqYBa1dhKKwci","Lembrete de login: GDI e Newcon (dias de relatório)","0 11 5-28 * *",True,D+"28T14:06:22.383319Z",D+"27T14:07:02.412130Z","",(S,D+"27T14:07:02.393319Z",D+"27T14:07:22.664588Z"),False),
 T("trig_01Rh1Jq2A15K7sKNtEzUDcxz","Cancelados automático (Newcon → Fibonacci Pro)","15 11,15 11-28 * *",True,D+"28T14:15:00Z",D+"27T19:08:39.183024Z","",(S,D+"27T19:08:39.167428Z",D+"27T19:09:24.301668Z"),True)],
3:[T("trig_01JrNT6MXWbC513wRvxfuLNB","Inadimplência automática (GDI → Fibonacci Pro)","15 11,15 1-9,11-31 * *",True,D+"28T14:15:00Z",D+"27T19:08:27.496865Z","",(S,D+"27T19:08:27.480980Z",D+"27T19:09:09.826955Z"),True),
 T("trig_015ZR4w2L5cQcd7GkWQ9BSWL","Ateliê Pro · Radar de Tendências","41 6 * * 1,4",True,D+"30T09:41:00Z",D+"26T09:41:21.079019Z","",None,False),
 T("trig_016vrxm5dHNx4Pi5ihxJuPdm","Ateliê Pro · Distribuição","0 8-20 * * *",True,D+"27T22:08:00.721050Z",D+"27T21:08:34.087643Z","",None,False),
 T("trig_016dQawagYX87wGQkWYcoq3P","Ateliê Pro · Pedidos e Ajustes","0 8-20 * * *",True,D+"27T22:00:52.508521Z",D+"27T21:01:11.033693Z","",None,False)],
4:[T("trig_01EhRXAeYnvQe1wt7R2uwoLM","Ateliê Pro · Pauta da semana","31 6 * * 1",True,D+"30T09:31:00Z",D+"23T09:31:32.393194Z","",None,False)],
6:[T("trig_014z1YSyQwrYpqpQMixygbjY","Agente do Dossiê","17 11,16 1-10 * *",True,"2026-12-01T14:17:00Z",D+"10T19:17:07.624855Z","",(S,D+"10T19:17:07.611206Z",D+"10T19:17:28.960300Z"),False),
 T("trig_01GdVjCcdE9kKC6i3qPa46bj","Backup diário do Fibonacci Pro","58 22 * * *",True,D+"28T01:58:00Z",D+"27T01:58:18.101879Z","",(S,D+"27T01:58:18.081325Z",D+"27T02:01:43.620994Z"),False)],
8:[T("trig_01Aja2WF4sSZ7jEBHaFc4jz7","Diretor de Presença no Google","43 9 * * 1-5",True,D+"30T12:43:00Z",D+"27T12:43:31.593006Z","",(S,D+"27T12:43:31.576141Z",D+"27T12:44:40.428870Z"),False),
 T("trig_01YL6yZMsW9a2vXL1E3YgR9y","Diretor de Prova Social","13 9 * * 1-5",True,D+"30T12:13:00Z",D+"27T12:13:49.212591Z","",(S,D+"27T12:13:49.194230Z",D+"27T12:14:47.496805Z"),False),
 T("trig_01Jx1fEYGuzSnFyPXHqnQsSN","Diretor de Conversão","37 7-17 * * 1-5",False,D+"02T10:37:00Z",None,"",None,False)],
9:[T("trig_01C6yAamaybyyRigvdet9sAw","Diretor de Distribuição","27 7-18 * * 1-5",False,D+"02T10:27:00Z",None,"",None,False),
 T("trig_01XGTDcnrWYouaSsn7YLBaz4","Diretor de Vídeo","33 8 * * 1-5",True,D+"30T11:33:00Z",D+"27T11:33:39.760661Z","",(S,D+"27T11:33:39.737446Z",D+"27T11:34:47.417815Z"),False)],
10:[T("trig_01UNuFoXyEzGVEZLAuA5WyhA","Diretor de Performance","13 6 * * 1-5",True,D+"30T09:13:00Z",D+"27T09:13:39.635522Z","",(S,D+"27T09:13:39.616001Z",D+"27T09:15:51.505633Z"),False),
 T("trig_013GtYuq1yKGpKG4gfB9rUCe","Diretor de Copy","47 7-17 * * 1-5",False,D+"02T10:47:00Z",None,"",None,False)],
11:[T("trig_01EQU2VNXnjrwteCf3gNVHGi","Diretor de Arte (antigo, sem Google Drive)","37 7-18 * * 1-5",False,D+"04T10:37:00Z",D+"03T23:15:24.536605Z","",(S,D+"03T23:15:24.514939Z",D+"03T23:21:44.067752Z"),False)],
12:[T("trig_013qDfgkWgwuFv1RTh11W6a3","Radar de Conteúdo: alertas de última hora (Marketing do Pro)","40 12,17 * * 1-5",True,D+"30T15:40:00Z",D+"27T20:40:18.435511Z","",None,False)],
13:[T("trig_01R572WnfX9BA92CPRjGAoqv","Radar de Conteúdo: varredura da manhã (Marketing do Pro)","40 6 * * 1-5",True,D+"30T09:40:00Z",D+"27T09:40:28.918672Z","",None,False)],
14:[T("trig_01UqCZuVdFzqJAUtbHA5mEdp","Agente semanal de conteúdo (Marketing do Pro)","51 6 * * 1",True,D+"30T09:51:00Z",D+"23T09:51:34.104626Z","",None,False),
 T("trig_016xEPhd63KcZkpjWHarDZab","Painel comercial RD Station (Visão do CEO)","20 10,12,14,16,18 * * *",True,D+"27T21:20:00Z",D+"27T19:20:48.615191Z","",None,False),
 T("trig_018RkBPSAT1u23qY1RevifpD","Verificação dos relatórios HS (alertas do Fibonacci Pro)","20 10,12,16 * * 1-5",True,D+"30T13:20:00Z",D+"27T19:20:15.477892Z","",(S,D+"27T19:20:15.460333Z",D+"27T19:21:35.667958Z"),False)],
15:[T("trig_019kZBqKCTE9ygBqgVGUDrky","Agenda diária de retornos de cobrança (8h50)","50 8 * * 1-5",True,D+"30T11:50:00Z",D+"27T11:51:15.924468Z","",(S,D+"27T11:51:15.907066Z",D+"27T11:51:39.264704Z"),False),
 T("trig_014rBkBwVMMbz8jbRZWbt2Lc","Reserva: Relatório 3 de inadimplentes (dia 5/6)","5 16 5-9 * *",True,"2026-12-05T19:05:00Z",D+"09T19:05:09.984174Z","",(S,D+"09T19:05:09.970760Z",D+"09T19:05:20.209454Z"),False),
 T("trig_015m1N5ukFCxmw6h3BdWeurD","Reserva: relatório de inadimplentes HS (R1 e R2)","5 16 11-20 * *",True,"2026-12-11T19:05:00Z",D+"20T19:05:42.743552Z","",(S,D+"20T19:05:42.721969Z",D+"20T19:06:01.740329Z"),False),
 T("trig_018RA4weurk8AdwEzugUZ1hk","Lembrete mensal: relatório de cancelados HS","10 9 13 * *",False,D+"13T12:10:00Z",None,"",None,False)],
16:[T("trig_015jBNUM11edNYmurZFXD25x","Relatório quinzenal de reativação de cancelados","45 8 1,16 * *",True,"2026-12-01T11:45:00Z",D+"16T11:45:29.977129Z","",(S,D+"16T11:45:29.962201Z",D+"16T11:48:30.552611Z"),False)],
}
for n,l in pages.items(): json.dump(l,open(f"pag_{n}.json","w"),ensure_ascii=False,indent=1)
print(sum(len(l) for l in pages.values()))
