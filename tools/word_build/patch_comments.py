# Antworten auf Jonas' Kommentare aktualisieren / ergänzen (22.12.); nach patch_ch4.py ausführen
import re, subprocess, glob
R='/tmp/w29/new/'; W=R+'word/'
CP=glob.glob('/root/.claude/skills/synced/*/docx/scripts/comment.py')[0]
rd=lambda f:open(W+f,encoding='utf-8').read()
def wr(f,s): open(W+f,'w',encoding='utf-8').write(s)
def info():
    c=rd('comments.xml'); e=rd('commentsExtended.xml')
    pid={}
    for m in re.finditer(r'<w:comment ([^>]*)>(.*?)</w:comment>',c,re.S):
        pid[re.search(r'w:id="(\d+)"',m.group(1)).group(1)]=re.findall(r'w14:paraId="(\w+)"',m.group(2))[-1]
    par={re.search(r'paraId="(\w+)"',x).group(1):(re.search(r'paraIdParent="(\w+)"',x) or [0,None])[1] for x in re.findall(r'<w15:commentEx [^>]*>',e)}
    return pid,par
def antwort(parent):
    pid,par=info(); r=[k for k,v in pid.items() if par.get(v)==pid[parent]]
    assert len(r)==1,(parent,r); return r[0]
AENDERN={
 '43':'korrigiert: Der Satz beschreibt jetzt nur noch das Klassenschema. Teilnehmende und LLM vergeben je eine Klasse, optional eine Zweitwahl; die Referenz lässt mehrere Labels zu (Abschnitt 4.1.2).',  # 22.12. vorgemerkt für r39
 '69':'korrigiert: Satz und Vergleich gestrichen. α bezieht sich auf die erste Referenz (E1 und E2 der 199 Baugruppen) und beträgt 0,808.',
 '31':'korrigiert: Datensatz als 199 Baugruppen beschrieben. Die Aufteilung (14 für die Prompt-Entwicklung, 185 für die Evaluation) steht in Abschnitt 5.1.',
 '42':'korrigiert: Abschnitt 2.1 ergänzt',
 '9':'korrigiert: TP, TN, FP und FN werden im Text nicht mehr verwendet und sind aus dem Verzeichnis entfernt.',  # r40
 '73':'korrigiert: menschliche Klassifikationsleistung als Vergleichsbasis ergänzt, Ergebnisse in Abschnitt 5.6',
 '50':'korrigiert: Die Einschätzung trifft die klassifizierende Person. Neben dem Bewegungsablauf sind jetzt auch die beteiligten Aktoren und die Achsanordnung genannt.'}
NEU={'63':'Erste Gründe stehen in Abschnitt 4.5.1, die Verteilung der mehrdeutigen Baugruppen in 5.2 und die Fehleranalyse in 5.7. Die Diskussion der Gründe folgt in Kapitel 6.',
 '67':'Wird im Anhang ergänzt.','71':'Wird im Anhang ergänzt.'}
for p,t in AENDERN.items():
    i=antwort(p); c=rd('comments.xml')
    m=re.search(r'<w:comment [^>]*w:id="%s"[^>]*>.*?</w:comment>'%i,c,re.S)
    n=len(re.findall(r'<w:t[ >]',m.group(0))); assert n==1,(p,n)
    wr('comments.xml',c[:m.start()]+re.sub(r'(<w:t(?: [^>]*)?>)[^<]*(</w:t>)',lambda k:k.group(1)+t+k.group(2),m.group(0))+c[m.end():])
# Lob (#64): Antwort entfernen
i=antwort('64'); q=info()[0][i]
c=rd('comments.xml'); wr('comments.xml',re.sub(r'\s*<w:comment [^>]*w:id="%s"[^>]*>.*?</w:comment>'%i,'',c,flags=re.S))
ids=rd('commentsIds.xml'); dm=re.search(r'<w16cid:commentId [^>]*paraId="%s"[^>]*>'%q,ids); du=re.search(r'durableId="(\w+)"',dm.group(0)).group(1)
wr('commentsIds.xml',ids.replace(dm.group(0),''))
wr('commentsExtended.xml',re.sub(r'<w15:commentEx [^>]*paraId="%s"[^>]*>'%q,'',rd('commentsExtended.xml'),count=1))
wr('commentsExtensible.xml',re.sub(r'<w16cex:commentExtensible [^>]*durableId="%s"[^>]*?(?:/>|>.*?</w16cex:commentExtensible>)'%du,'',rd('commentsExtensible.xml'),flags=re.S))
d=rd('document.xml')
d=re.sub(r'<w:commentRange(?:Start|End) w:id="%s"/>'%i,'',d)
d=re.sub(r'<w:r(?: [^>]*)?>(?:(?!</w:r>).)*?<w:commentReference w:id="%s"/></w:r>'%i,'',d,flags=re.S)
wr('document.xml',d)
for p,t in NEU.items():
    vor=set(info()[0]); print(subprocess.run(['python3',CP,R,t,'--parent',p,'--author','Duanni Wang','--initials','DW'],capture_output=True,text=True).stderr[-200:])
    n=(set(info()[0])-vor).pop(); d=rd('document.xml')
    d=d.replace(f'<w:commentRangeStart w:id="{p}"/>',f'<w:commentRangeStart w:id="{p}"/><w:commentRangeStart w:id="{n}"/>',1)
    m=re.search(r'<w:r(?: [^>]*)?>(?:(?!</w:r>).)*?<w:commentReference w:id="%s"/></w:r>'%p,d,re.S); assert m
    d=d[:m.end()]+f'<w:commentRangeEnd w:id="{n}"/>'+m.group(0).replace(f'w:id="{p}"',f'w:id="{n}"')+d[m.end():]
    wr('document.xml',d)
# commentsExtended verweist bei mehrabsätzigen Kommentaren auf den LETZTEN Absatz
c=rd('comments.xml'); e=rd('commentsExtended.xml')
for m in re.finditer(r'<w:comment [^>]*>.*?</w:comment>',c,re.S):
    ps=re.findall(r'w14:paraId="(\w+)"',m.group(0))
    for x in ps[:-1]: e=e.replace(f'paraIdParent="{x}"',f'paraIdParent="{ps[-1]}"')
wr('commentsExtended.xml',e)
print('Kommentare aktualisiert')
