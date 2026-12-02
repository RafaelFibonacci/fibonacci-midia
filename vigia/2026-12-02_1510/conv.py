import json
S="ROUTINE_RUN_STATUS_SUCCEEDED"
def T(id,name,cron,en,nxt,lf,susp="",lr=None,mac=False):
    return {"id":id,"name":name,"cron_expression":"CRON_TZ=America/Sao_Paulo "+cron,"enabled":en,"next_run_at":nxt,"last_fired_at":lf,"suspension_reason":susp,"ended_reason":"","last_run":({"status":lr[0],"fired_at":lr[1],"finished_at":lr[2]} if lr else None),"mac":mac}
L=[
T("trig_01Nne8nPTQhRyjwNngL3NzLa","Agente de viagens: milhas Azul e passagens internacionais","47 18 * * *",True,"2026-12-02T21:47:00Z","2026-12-01T21:47:26.083244Z"),
T("trig_01FjvHucRYRwySXqy2aESJmu","Vigia das Automações (Fibonacci Pro)","0 8-19 * * *",True,"2026-12-02T19:09:15.793742Z","2026-12-02T18:10:15.480601Z",lr=("ROUTINE_RUN_STATUS_PENDING","2026-12-02T18:10:15.456938Z",None)),
T("trig_01TipbJMGKhBaL538zcXbB4m","Vendas semanais (GDI → Alocação)","35 11,15 * * 1",True,"2026-12-07T14:35:00Z","2026-11-30T18:36:05.615362Z",lr=(S,"2026-11-30T18:36:05.597413Z","2026-11-30T18:36:59.877803Z"),mac=True),
T("trig_01U9HYhJ3e3Y5BiJtAg8VH3H","Propostas → RD Station pelo Mac (Fibonacci Pro)","7 8-19 * * *",False,"2026-12-02T19:07:00Z","2026-12-02T17:46:35.766641Z",susp="device_absent",lr=(S,"2026-12-02T17:46:35.748438Z","2026-12-02T17:47:08.869963Z"),mac=True),
T("trig_01B4EZzgNp77DFp5yBd8YrYZ","Leitura do RD Station pelo Mac (Visão do CEO)","31 9-19 * * 1-5",True,"2026-12-02T18:31:00Z","2026-12-02T17:31:43.408252Z",lr=(S,"2026-12-02T17:31:43.392988Z","2026-12-02T17:38:25.890642Z"),mac=True),
T("trig_01GXZtc1x4PKQTdoJ1eVG2Cx","Leitura do RD Station pelo navegador (Visão do CEO)","31 9-19 * * 1-5",False,"2026-11-13T18:31:00Z","2026-11-13T17:53:26.769821Z",lr=(S,"2026-11-13T17:53:26.745038Z","2026-11-13T17:53:41.022588Z"),mac=True),
T("trig_01NfEGuTD5KBuprKJFkUCn3y","Propostas → RD Station (Fibonacci Pro)","7 8-19 * * *",False,"2026-11-13T18:07:00Z",None,mac=True),
T("trig_018gfbk7JTKaqYBa1dhKKwci","Lembrete de login: GDI e Newcon (dias de relatório)","0 11 5-28 * *",True,"2026-12-05T14:06:22.383319Z","2026-11-28T14:06:45.039313Z",lr=(S,"2026-11-28T14:06:45.025059Z","2026-11-28T14:06:58.639470Z")),
T("trig_01Rh1Jq2A15K7sKNtEzUDcxz","Cancelados automático (Newcon → Fibonacci Pro)","15 11,15 11-28 * *",False,"2026-12-11T14:15:00Z","2026-11-27T19:08:39.183024Z",susp="device_absent",lr=(S,"2026-11-27T19:08:39.167428Z","2026-11-27T19:09:24.301668Z"),mac=True),
T("trig_01JrNT6MXWbC513wRvxfuLNB","Inadimplência automática (GDI → Fibonacci Pro)","15 11,15 1-9,11-31 * *",True,"2026-12-02T18:15:00Z","2026-12-02T14:15:47.259735Z",lr=(S,"2026-12-02T14:15:47.242503Z","2026-12-02T14:16:22.917202Z"),mac=True),
T("trig_015ZR4w2L5cQcd7GkWQ9BSWL","Ateliê Pro · Radar de Tendências","41 6 * * 1,4",True,"2026-12-03T09:41:00Z","2026-11-30T09:41:13.820251Z"),
T("trig_016vrxm5dHNx4Pi5ihxJuPdm","Ateliê Pro · Distribuição","0 8-20 * * *",True,"2026-12-02T19:08:00.721050Z","2026-12-02T18:09:21.245018Z"),
T("trig_016dQawagYX87wGQkWYcoq3P","Ateliê Pro · Pedidos e Ajustes","0 8-20 * * *",True,"2026-12-02T19:00:52.508521Z","2026-12-02T18:01:28.293933Z"),
T("trig_01EhRXAeYnvQe1wt7R2uwoLM","Ateliê Pro · Pauta da semana","31 6 * * 1",True,"2026-12-07T09:31:00Z","2026-11-30T09:31:59.939065Z"),
T("trig_014z1YSyQwrYpqpQMixygbjY","Agente do Dossiê","17 11,16 1-10 * *",True,"2026-12-02T19:17:00Z","2026-12-02T14:17:50.974680Z",lr=(S,"2026-12-02T14:17:50.950609Z","2026-12-02T14:18:16.194538Z")),
T("trig_01GdVjCcdE9kKC6i3qPa46bj","Backup diário do Fibonacci Pro","58 22 * * *",True,"2026-12-03T01:58:00Z","2026-12-02T01:58:23.889733Z",lr=(S,"2026-12-02T01:58:23.875054Z","2026-12-02T02:01:54.059609Z")),
T("trig_01Aja2WF4sSZ7jEBHaFc4jz7","Diretor de Presença no Google","43 9 * * 1-5",True,"2026-12-03T12:43:00Z","2026-12-02T12:43:19.937363Z",lr=(S,"2026-12-02T12:43:19.915142Z","2026-12-02T12:44:14.734941Z")),
T("trig_01YL6yZMsW9a2vXL1E3YgR9y","Diretor de Prova Social","13 9 * * 1-5",True,"2026-12-03T12:13:00Z","2026-12-02T12:13:37.385327Z",lr=(S,"2026-12-02T12:13:37.368998Z","2026-12-02T12:14:24.175065Z")),
T("trig_01Jx1fEYGuzSnFyPXHqnQsSN","Diretor de Conversão","37 7-17 * * 1-5",False,"2026-11-02T10:37:00Z",None),
T("trig_01C6yAamaybyyRigvdet9sAw","Diretor de Distribuição","27 7-18 * * 1-5",False,"2026-11-02T10:27:00Z",None),
T("trig_01XGTDcnrWYouaSsn7YLBaz4","Diretor de Vídeo","33 8 * * 1-5",True,"2026-12-03T11:33:00Z","2026-12-02T11:33:58.291082Z",lr=(S,"2026-12-02T11:33:58.270621Z","2026-12-02T11:35:03.427852Z")),
T("trig_01UNuFoXyEzGVEZLAuA5WyhA","Diretor de Performance","13 6 * * 1-5",True,"2026-12-03T09:13:00Z","2026-12-02T09:14:19.232427Z",lr=(S,"2026-12-02T09:14:19.214708Z","2026-12-02T09:16:53.505751Z")),
T("trig_013GtYuq1yKGpKG4gfB9rUCe","Diretor de Copy","47 7-17 * * 1-5",False,"2026-11-02T10:47:00Z",None),
T("trig_01EQU2VNXnjrwteCf3gNVHGi","Diretor de Arte (antigo, sem Google Drive)","37 7-18 * * 1-5",False,"2026-11-04T10:37:00Z","2026-11-03T23:15:24.536605Z",lr=(S,"2026-11-03T23:15:24.514939Z","2026-11-03T23:21:44.067752Z")),
T("trig_013qDfgkWgwuFv1RTh11W6a3","Radar de Conteúdo: alertas de última hora (Marketing do Pro)","40 12,17 * * 1-5",True,"2026-12-02T20:40:00Z","2026-12-02T15:40:55.343859Z"),
T("trig_01R572WnfX9BA92CPRjGAoqv","Radar de Conteúdo: varredura da manhã (Marketing do Pro)","40 6 * * 1-5",True,"2026-12-03T09:40:00Z","2026-12-02T09:40:45.229177Z"),
T("trig_01UqCZuVdFzqJAUtbHA5mEdp","Agente semanal de conteúdo (Marketing do Pro)","51 6 * * 1",True,"2026-12-07T09:51:00Z","2026-11-30T09:51:11.452387Z"),
T("trig_016xEPhd63KcZkpjWHarDZab","Painel comercial RD Station (Visão do CEO)","20 10,12,14,16,18 * * *",True,"2026-12-02T19:20:00Z","2026-12-02T17:20:54.915498Z"),
T("trig_018RkBPSAT1u23qY1RevifpD","Verificação dos relatórios HS (alertas do Fibonacci Pro)","20 10,12,16 * * 1-5",True,"2026-12-02T19:20:00Z","2026-12-02T15:20:49.056487Z",lr=(S,"2026-12-02T15:20:49.038633Z","2026-12-02T15:22:13.113364Z")),
T("trig_019kZBqKCTE9ygBqgVGUDrky","Agenda diária de retornos de cobrança (8h50)","50 8 * * 1-5",True,"2026-12-03T11:50:00Z","2026-12-02T11:50:49.408641Z",lr=(S,"2026-12-02T11:50:49.389594Z","2026-12-02T11:51:03.834810Z")),
T("trig_014rBkBwVMMbz8jbRZWbt2Lc","Reserva: Relatório 3 de inadimplentes (dia 5/6)","5 16 5-9 * *",True,"2026-12-05T19:05:00Z","2026-11-09T19:05:09.984174Z",lr=(S,"2026-11-09T19:05:09.970760Z","2026-11-09T19:05:20.209454Z")),
T("trig_015m1N5ukFCxmw6h3BdWeurD","Reserva: relatório de inadimplentes HS (R1 e R2)","5 16 11-20 * *",True,"2026-12-11T19:05:00Z","2026-11-20T19:05:42.743552Z",lr=(S,"2026-11-20T19:05:42.721969Z","2026-11-20T19:06:01.740329Z")),
T("trig_018RA4weurk8AdwEzugUZ1hk","Lembrete mensal: relatório de cancelados HS","10 9 13 * *",False,"2026-11-13T12:10:00Z",None),
T("trig_015jBNUM11edNYmurZFXD25x","Relatório quinzenal de reativação de cancelados","45 8 1,16 * *",True,"2026-12-16T11:45:00Z","2026-12-01T11:45:43.321328Z",lr=(S,"2026-12-01T11:45:43.304665Z","2026-12-01T11:49:14.806835Z")),
]
json.dump(L,open("pag_1.json","w"),ensure_ascii=False,indent=1)
print(len(L))
