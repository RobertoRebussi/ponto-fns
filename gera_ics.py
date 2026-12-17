# Gera um calendario (.ics) por posicao (0 gerente, 1 peao A, 2 peao B) a partir de escala.json.
# Eventos so nos dias de trabalho; sem nomes. Horario local = UTC-3 (Brasil, sem horario de verao).
import json,glob,os,secrets,datetime as dt
AQUI=os.path.dirname(os.path.abspath(__file__))
E=json.load(open(os.path.join(AQUI,'escala.json'),encoding='utf-8'))['dias']
os.makedirs(os.path.join(AQUI,'cal'),exist_ok=True)
EV=[('A','07:20','07:30','Estar no serviço às 07:30','Entrada às 07:30. Estar no serviço.'),
    ('B','11:30','11:40','Hora do almoço','Almoço das 11:30 às 13:00.'),
    ('C','12:50','13:00','Voltar ao serviço às 13:00','Volta do almoço às 13:00 em ponto.'),
    ('D','17:24','17:34','Fim do expediente','Saída às 17:24.')]
def utc(dia,hm):
    d=dt.datetime.fromisoformat(dia+'T'+hm+':00')+dt.timedelta(hours=3)
    return d.strftime('%Y%m%dT%H%M%SZ')
def esc(t): return t.replace('\\','\\\\').replace(';','\\;').replace(',','\\,').replace('\n','\\n')
_n=dt.datetime.now(dt.timezone.utc); agora=_n.strftime('%Y%m%dT%H%M%SZ'); seq=int((_n-dt.datetime(2026,12,1,tzinfo=dt.timezone.utc)).total_seconds()//60)
for pos in range(3):
    ex=glob.glob(os.path.join(AQUI,'cal',f'p{pos}-*.ics'))
    nome=os.path.basename(ex[0]) if ex else f'p{pos}-{secrets.token_hex(6)}.ics'
    L=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//Escala FNS//PT-BR','CALSCALE:GREGORIAN','METHOD:PUBLISH',
       'X-WR-CALNAME:Escala de trabalho','X-WR-TIMEZONE:America/Fortaleza','REFRESH-INTERVAL;VALUE=DURATION:PT1H','X-PUBLISHED-TTL:PT1H']
    for dia in sorted(E):
        v=E[dia][pos]
        if v=='F': continue
        for k,ini,fim,tit,desc in EV:
            if v=='H' and k in ('C','D'): continue
            L+=['BEGIN:VEVENT',f'UID:fns-{pos}-{dia}-{k}@ponto-fns',f'DTSTAMP:{agora}',f'SEQUENCE:{seq}',
                f'DTSTART:{utc(dia,ini)}',f'DTEND:{utc(dia,fim)}',f'SUMMARY:{esc(tit)}',f'DESCRIPTION:{esc(desc)}',
                'TRANSP:TRANSPARENT','BEGIN:VALARM','ACTION:DISPLAY',f'DESCRIPTION:{esc(tit)}','TRIGGER:PT0S','END:VALARM','END:VEVENT']
    L.append('END:VCALENDAR')
    open(os.path.join(AQUI,'cal',nome),'w',encoding='utf-8',newline='').write('\r\n'.join(L)+'\r\n')
    print(nome, sum(1 for x in L if x=='BEGIN:VEVENT'),'eventos')
