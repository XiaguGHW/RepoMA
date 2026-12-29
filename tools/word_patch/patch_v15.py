"""Word der Nutzerin (29.12. 14:10, IKTD-Zitierstil) -> v1.5: neue Abbildungen, Beschriftungen, Tabellenkopf, Erklaerung, et al. kursiv, Antworten. Aufruf: patch_v15.py SRC OUT
Texte kommen aus den md-Dateien; Zotero-Felder bleiben an ihrer Stelle, neue ICED-Zitate sind Kopien des Feldes "(2027)" aus 4.1."""
import sys,re,copy,json,random,string,zipfile,io
from lxml import etree
from PIL import Image
T='/home/claude/repoma/thesis/'
W='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}';X='{http://www.w3.org/XML/1998/namespace}space';R='{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
SRC,OUT=sys.argv[1:3]; z=zipfile.ZipFile(SRC); root=etree.fromstring(z.read('word/document.xml')); body=root[0]; random.seed(27)
txt=lambda e:''.join(t.text or '' for t in e.iter(W+'t'))
sty=lambda p:(p.find(f'{W}pPr/{W}pStyle').get(W+'val') if p.find(f'{W}pPr/{W}pStyle') is not None else '')
zot=lambda:[''.join(i.text or '' for i in p.iter(W+'instrText')) for p in body.iter(W+'p') if any('ZOTERO' in (i.text or '') for i in p.iter(W+'instrText'))]
allz=lambda:[i.text for i in root.iter(W+'instrText') if 'ADDIN ZOTERO' in (i.text or '')]
z0=allz(); com0=len(list(root.iter(W+'commentReference')))
md5=open(T+'chapter_5_R3.md').read().split('\n'); md4=open(T+'chapter_4.md').read().split('\n'); mdB=open(T+'appendix_B.md').read().split('\n')
def M(start,src=md5):
    c=[l.strip() for l in src if l.strip().startswith(start)]; assert len(c)==1,(start,len(c)); return c[0]
def find(start,style=None):
    c=[p for p in body if p.tag==W+'p' and txt(p).startswith(start) and 'erzeichnis' not in sty(p)]; assert len(c)==1,(start,len(c)); return c[0]
done=[]
def segs(p):
    """Liste: ('t',[runs]) / ('f',[runs]) der obersten Ebene."""
    o=[('t',[])];d=0
    for r in p.findall(W+'r'):
        c=r.find(W+'fldChar'); ty=c.get(W+'fldCharType') if c is not None else None
        if ty=='begin':
            d+=1
            if d==1: o.append(('f',[]))
        o[-1][1].append(r)
        if ty=='end':
            d-=1
            if d==0: o.append(('t',[]))
    return o
CITE=re.compile(r' ?\([^()]*\b(?:19|20)\d\d\b[^()]*\)')
def settext(p,new):
    """Text ersetzen; Zitate im md-Text (Klammern mit Jahr) entsprechen der Reihe nach den vorhandenen Feldern."""
    S=segs(p); nf=sum(k=='f' for k,_ in S); parts=[new]
    if nf:
        cs=[m for m in CITE.finditer(new)]; assert len(cs)==nf,(nf,[c.group(0) for c in cs]); parts=[];pos=0
        for m in cs: parts.append(new[pos:m.start()]+(' ' if m.group(0)[0]==' ' else '')); pos=m.end()
        parts.append(new[pos:])
    ts=[g for k,g in S if k=='t']; assert len(ts)==len(parts)
    for g,s in zip(ts,parts):
        tx=[t for r in g for t in r.findall(W+'t')]
        if not tx: assert not s.strip(),s; continue
        fm={etree.tostring(r.find(W+'rPr')) if r.find(W+'rPr') is not None else b'' for r in g if (txt(r)).strip()}
        if len(fm)>1: print('  Hinweis: gemischte Formatierung in',s[:50])
        tx[0].text=s; tx[0].set(X,'preserve')
        for t in tx[1:]: t.text=''
def rep(p,a,b):
    ts=list(p.iter(W+'t')); full=txt(p); assert full.count(a)==1,(full.count(a),a); s=full.index(a);e=s+len(a);pos=0;f=True
    for t in ts:
        x=t.text or '';q0,pos=pos,pos+len(x);l,r=max(s,q0),min(e,pos)
        if l<r: t.text=x[:l-q0]+(b if f else '')+x[r-q0:];f=False;t.set(X,'preserve')
def clone(p,text):
    q=copy.deepcopy(p)
    for k in list(q.attrib): del q.attrib[k]
    rs=q.findall(W+'r'); first=next(r for r in rs if r.find(W+'t') is not None)
    for e in list(q):
        if e.tag!=W+'pPr' and e is not first: q.remove(e)
    for e in list(first):
        if e.tag not in(W+'rPr',W+'t'): first.remove(e)
    tt=first.findall(W+'t'); tt[0].text=text; tt[0].set(X,'preserve'); [first.remove(t) for t in tt[1:]]
    return q
def cell(tbl_after,old,new):
    t=tbl_after.getnext()
    while t.tag!=W+'tbl': t=t.getnext()
    c=[x for x in t.iter(W+'tc') if txt(x)==old]; assert len(c)==1,(old,len(c)); rep(c[0],old,new)
def cite(prefix=None):
    for p in body.iter(W+'p'):
        for k,g in segs(p):
            if k=='f' and ''.join(txt(r) for r in g)=='(2027)': src=g; break
        else: continue
        break
    rs=[copy.deepcopy(r) for r in src]; ins=[i for r in rs for i in r.iter(W+'instrText')]; full=''.join(i.text for i in ins)
    i,j=full.index('{'),full.rindex('}')+1; J=json.loads(full[i:j]); assert 'Accuracy, Ambiguity' in J['citationItems'][0]['itemData']['title']
    J['citationID']=''.join(random.choice(string.ascii_letters+string.digits) for _ in range(8))
    if prefix:
        v=f'({prefix}Fastabend et al., 2027)'; c=J['citationItems'][0]; c.pop('suppress-author',None); c['prefix']=prefix
        J['properties'].update(formattedCitation=v,plainCitation=v)
        ts=[t for r in rs for t in r.iter(W+'t')]; ts[0].text=v; [setattr(t,'text','') for t in ts[1:]]
    ins[0].text=full[:i]+json.dumps(J,ensure_ascii=False)+full[j:]; ins[0].set(X,'preserve'); [setattr(q,'text','') for q in ins[1:]]
    for r in rs:
        for l in r.findall(W+'lastRenderedPageBreak'): r.remove(l)
    return rs
def split_insert(p,marker,runs):
    r=next(r for r in p.findall(W+'r') if any(marker in (t.text or '') for t in r.findall(W+'t'))); t=next(t for t in r.findall(W+'t') if marker in t.text)
    a,b=t.text.split(marker); r2=copy.deepcopy(r); t.text=a; t.set(X,'preserve'); t2=next(q for q in r2.findall(W+'t') if marker in q.text); t2.text=b; t2.set(X,'preserve')
    at=r
    for q in runs+[r2]: at.addnext(q); at=q
def caption(p,old,new):
    ts=[t for t in p.iter(W+'t')]; rep(p,old,new)
md6=open(T+'chapter_6.md').read().split('\n')
def after(p,t): q=clone(p,t); p.addnext(q); return q
def yellow(p,s_):
    r=next(r for r in p.findall(W+'r') if any(s_ in (t.text or '') for t in r.findall(W+'t'))); t=next(t for t in r.findall(W+'t') if s_ in t.text); assert len(r.findall(W+'t'))==1
    a_,b_=t.text.split(s_); r1,r2=copy.deepcopy(r),copy.deepcopy(r); t.text=a_; t.set(X,'preserve')
    for q,v in((r1,s_),(r2,b_)):
        for x in list(q):
            if x.tag not in(W+'rPr',W+'t'): q.remove(x)
        q.find(W+'t').text=v; q.find(W+'t').set(X,'preserve')
    pr=r1.find(W+'rPr')
    if pr is None: pr=etree.Element(W+'rPr'); r1.insert(0,pr)
    h=etree.Element(W+'highlight'); h.set(W+'val','yellow')
    later=[W+k for k in('u','effect','bdr','shd','fitText','vertAlign','rtl','cs','em','lang','eastAsianLayout','specVanish','oMath')]
    nx=next((k for k in pr if k.tag in later),None); pr.append(h) if nx is None else nx.addprevious(h)
    r.addnext(r1); r1.addnext(r2)
# Abbildungen
rels={m[1]:m[2] for m in [(0,re.search(r'\bId="([^"]+)"',x)[1],re.search(r'Target="([^"]+)"',x)[1]) for x in re.findall(r'<Relationship [^>]*>',z.read('word/_rels/document.xml.rels').decode())]}
blips=[e.get(R+'embed') for e in root.iter() if e.tag.endswith('}blip')]; new={}
def picture(capt,path,cm,descr):
    ip=find(capt).getprevious(); e=[x for x in ip.iter() if x.tag.endswith('}blip')][0]; rid=e.get(R+'embed'); assert blips.count(rid)==1
    new['word/'+rels[rid]]=open(path,'rb').read(); w,hh=Image.open(path).size; cx=int(cm*360000); cy=int(cx*hh/w)
    for x in ip.iter():
        n=etree.QName(x).localname
        if n in('extent','ext') and x.get('cx'): x.set('cx',str(cx)); x.set('cy',str(cy))
        if n=='docPr': x.set('descr',descr)
        if n=='srcRect': [x.attrib.pop(k) for k in list(x.attrib)]

F=T+'figures/';C='/tmp/cad/neu/';WF=16.5
for c,f,d in [('Figure 1.1',F+'fig_1_1_structure_v2.png','Structure of the thesis'),('Figure 3.1',F+'fig_3_1_research_approach_v3.png','Research approach'),('Figure 4.1',C+'fig_4_1.png','Examples of the seven classes'),('Figure 4.2',F+'fig_4_2_decision_logic_v3.png','Decision flowchart of the codebook'),('Figure 4.3',F+'fig_4_3_workshop_template_v2.png','Structure of the classification template'),('Figure 4.4',C+'fig_4_4.png','Examples of the three ambiguity regimes'),('Figure 5.1',F+'fig_5_1_reference_development_v2.png','Establishment of the final reference'),('Figure 5.2',F+'fig_5_2_accuracy_ci_v2.png','Accuracy with confidence intervals'),('Figure 5.3',F+'fig_5_3_konfusion_r3_iced.png','Confusion matrices'),('Figure 5.4',F+'fig_5_4_error_causes_v2.png','Primary causes of misclassification'),('Figure 5.5',C+'fig_5_5.png','Examples of misclassified assemblies'),('Figure 5.6',F+'fig_5_6_cost_accuracy_v2.png','Cost and accuracy'),('Figure 6.1',F+'fig_6_1_assistant_workflow_v2.png','Workflow of the Bosch Assembly Assistant')]:
    picture(c+':',f,WF,d)
# Text: 5.7 Farbe, 2.5 Grenzen der Koeffizienten
def bodyp(s_):
    c=[p for p in body if p.tag==W+'p' and s_ in txt(p)]; assert len(c)==1,(s_,len(c)); return c[0]
rep(bodyp('in all other cells (red) are errors'),'in all other cells (red) are errors','in all other cells (orange background) are errors')
a='considering values between 0.667 and 0.800 only for tentative conclusions.'
rep(bodyp(a),a,a+' Both kinds of coefficient assume that each item has exactly one correct category. If an item can reasonably be assigned to several categories, different but equally valid choices are counted as disagreement. A low value can therefore result from ambiguous items and does not necessarily indicate careless annotation or unclear guidelines.')
# Absatz in 4.x stand in der Formatvorlage "Beschriftung"
p=find('Prior to the workshops'); n=p.getnext(); pp=p.find(W+'pPr'); q=n.find(W+'pPr'); p.replace(pp,copy.deepcopy(q))
for r in p.iter(W+'r'):
    pr=r.find(W+'rPr')
    if pr is not None: [pr.remove(x) for x in list(pr) if x.tag in(W+'b',W+'bCs')]
# Beschriftungen: nur "Figure X.Y:" fett
def setb(r,on):
    pr=r.find(W+'rPr')
    if pr is None: pr=etree.Element(W+'rPr'); r.insert(0,pr)
    for x in pr.findall(W+'b'): pr.remove(x)
    b=etree.Element(W+'b')
    if not on: b.set(W+'val','0')
    i=0
    for k,x in enumerate(pr):
        if x.tag in(W+'rStyle',W+'rFonts'): i=k+1
    pr.insert(i,b)
ncap=0
for p in body.iter(W+'p'):
    if sty(p)!='Beschriftung' or not re.match(r'(Figure|Table) [\dA-E]+\.\d+:',txt(p)): continue
    seen=False; ncap+=1
    for r in list(p.iter(W+'r')):
        t=r.find(W+'t')
        if seen: setb(r,False); continue
        x=''.join(q.text or '' for q in r.findall(W+'t'))
        if ':' in x:
            seen=True; i=x.index(':')+1
            if x[i:]:
                assert len(r.findall(W+'t'))==1; r2=copy.deepcopy(r)
                for y in list(r2):
                    if y.tag not in(W+'rPr',W+'t'): r2.remove(y)
                t.text=x[:i]; r2.find(W+'t').text=x[i:]; r2.find(W+'t').set(X,'preserve'); r.addnext(r2); setb(r2,False)
        setb(r,True)
print('Beschriftungen',ncap)
# Tabellenkoepfe einheitlich
nt=0
for t in body.iter(W+'tbl'):
    h=[s_ for s_ in t.findall(W+'tr')[0].iter(W+'shd') if s_.get(W+'fill')=='E7E6E6']
    if h: nt+=1; [s_.set(W+'fill','BFBFBF') for s_ in h]
print('Tabellenkoepfe',nt)
# "et al." im Fliesstext kursiv
ne=0
def ital(r):
    pr=r.find(W+'rPr')
    if pr is None: pr=etree.Element(W+'rPr'); r.insert(0,pr)
    if pr.find(W+'i') is None:
        i=0
        for k,x in enumerate(pr):
            if x.tag in(W+'rStyle',W+'rFonts',W+'b',W+'bCs'): i=k+1
        pr.insert(i,etree.Element(W+'i'))
for p in list(body.iter(W+'p')):
    if 'erzeichnis' in sty(p) or 'et al.' not in txt(p): continue
    for k,g in segs(p):
        if k!='t': continue
        for r in g:
            cur=r
            while True:
                t=cur.find(W+'t')
                if t is None or len(cur.findall(W+'t'))!=1 or 'et al.' not in (t.text or '') or t.text=='et al.': break
                a_,b_=t.text.split('et al.',1); m_=copy.deepcopy(cur); e_=copy.deepcopy(cur)
                for q,v in((m_,'et al.'),(e_,b_)):
                    for y in list(q):
                        if y.tag not in(W+'rPr',W+'t'): q.remove(y)
                    q.find(W+'t').text=v; q.find(W+'t').set(X,'preserve')
                t.text=a_; t.set(X,'preserve'); cur.addnext(m_); m_.addnext(e_); ital(m_); ne+=1; cur=e_
print('et al. kursiv',ne)
# Erklaerung zur Masterarbeit
h=[p for p in body if p.tag==W+'p' and txt(p)=='Rechtlicher Hinweis'][-1]; p1=h.getnext(); 
while not txt(p1).startswith('Die Verfasserin'): p1=p1.getnext()
rest=[]; q=p1.getnext()
while q is not None and q.tag==W+'p' and not txt(q) and q.find(W+'pPr/'+W+'sectPr') is None and not any(e.tag.endswith(('}drawing','}pict','}br')) for e in q.iter()): rest.append(q); q=q.getnext()
print('leere Absaetze danach',len(rest),'dann',None if q is None else etree.QName(q).localname)
E1='Ich versichere hiermit, dass ich, Duanni Wang, M. Eng., die vorliegende Masterarbeit selbstständig angefertigt, keine anderen als die angegebenen Hilfsmittel benutzt und sowohl wörtliche, als auch sinngemäß entlehnte Stellen als solche kenntlich gemacht habe. Die Regeln zum Einsatz generativer künstlicher Intelligenz habe ich entsprechend befolgt. Mir ist bewusst, dass die ungekennzeichnete Übernahme fremden geistigen Eigentums und KI generierter Inhalte als Täuschungsversuch gewertet wird. Ich versichere, dass ich die Arbeit weder vollständig noch in Teilen bereits veröffentlicht habe und dass das elektronische Exemplar mit den gedruckten Exemplaren übereinstimmt. Weiterhin versichere ich, dass die Arbeit in gleicher oder ähnlicher Form noch keiner anderen Prüfungsbehörde vorgelegen hat und weder vollständig noch in wesentlichen Teilen Gegenstand eines anderen Prüfungsverfahrens ist oder war.'
q=h.getprevious(); nl=0
while q.tag==W+'p' and not txt(q) and q.find(W+'pPr/'+W+'sectPr') is None and not any(e.tag.endswith(('}drawing','}pict','}br')) for e in q.iter()):
    v=q.getprevious(); body.remove(q); q=v; nl+=1
print('leere Absaetze vor Rechtlicher Hinweis entfernt',nl)
pp=h.find(W+'pPr')
if pp is None: pp=etree.Element(W+'pPr'); h.insert(0,pp)
i=1 if pp.find(W+'pStyle') is not None else 0
hc=copy.deepcopy(h); pp.insert(i,etree.Element(W+'pageBreakBefore'))
k=rest[2] if len(rest)>2 else p1
hh_=clone(hc,'Erklärung zur Masterarbeit'); k.addnext(hh_); e1=clone(p1,E1); hh_.addnext(e1); at=e1
for v in('','','','_______________________________          _______________________________','Ort, Datum                                                         Unterschrift'):
    n_=clone(p1,v); at.addnext(n_); at=n_
for x in rest[3:]: body.remove(x)
# Antworten auf Kommentare
W14='{http://schemas.microsoft.com/office/word/2010/wordml}';W15='{http://schemas.microsoft.com/office/word/2012/wordml}';CID='{http://schemas.microsoft.com/office/word/2016/wordml/cid}';CEX='{http://schemas.microsoft.com/office/word/2018/wordml/cex}'
cx={n:etree.fromstring(z.read(f'word/{n}.xml')) for n in('comments','commentsExtended','commentsIds','commentsExtensible')}
nid=max(int(c.get(W+'id')) for c in cx['comments'])+1; nrep=0
for start,ans in [('D: Schriftgrösse','korrigiert: Abbildungen einheitlich neu erstellt, Schrift wie im Text, Layout nach dem ICED-Paper. Ausnahme: Abb. 5.3, dort ist die Schrift aus Platzgründen kleiner'),('Schriftart und Schriftgröße der Abb','korrigiert: siehe Abbildung 1.1'),('Gut gegenübergestellt','korrigiert: Grenzen der Koeffizienten bei Mehrdeutigkeit ergänzt')]:
    par=[c for c in cx['comments'] if txt(c).startswith(start) and 'Fastabend' in c.get(W+'author')]; assert len(par)==1; par=par[0]; pid=[p.get(W14+'paraId') for p in par.iter(W+'p')][-1]
    tpl=[c for c in cx['comments'] if c.get(W+'author')=='Duanni Wang'][-1]; c=copy.deepcopy(tpl); npid='%08X'%random.randrange(0x10000000,0x7FFFFFF0); did='%08X'%random.randrange(0x10000000,0x7FFFFFF0)
    c.set(W+'id',str(nid)); c.set(W+'date','2026-12-29T14:30:00Z'); ps=c.findall(W+'p'); [c.remove(x) for x in ps[1:]]; ps[0].set(W14+'paraId',npid); ts=list(c.iter(W+'t')); ts[0].text=ans; [setattr(t,'text','') for t in ts[1:]]
    par.addnext(c)
    e=etree.SubElement(cx['commentsExtended'],W15+'commentEx'); e.set(W15+'paraId',npid); e.set(W15+'paraIdParent',pid); e.set(W15+'done','0')
    e=etree.SubElement(cx['commentsIds'],CID+'commentId'); e.set(CID+'paraId',npid); e.set(CID+'durableId',did)
    e=etree.SubElement(cx['commentsExtensible'],CEX+'commentExtensible'); e.set(CEX+'durableId',did); e.set(CEX+'dateUtc','2026-12-29T13:30:00Z')
    o=par.get(W+'id')
    for tag in('commentRangeStart','commentRangeEnd'):
        m=[x for x in root.iter(W+tag) if x.get(W+'id')==o][0]; y=copy.deepcopy(m); y.set(W+'id',str(nid)); m.addnext(y); y.tail=None
    rr=[r for r in root.iter(W+'r') if r.find(W+'commentReference') is not None and r.find(W+'commentReference').get(W+'id')==o][0]; y=copy.deepcopy(rr); y.find(W+'commentReference').set(W+'id',str(nid)); rr.addnext(y)
    nid+=1; nrep+=1
for n,r_ in cx.items(): new[f'word/{n}.xml']=etree.tostring(r_,xml_declaration=True,encoding='UTF-8',standalone=True)
com0+=nrep
assert sorted(z0)==sorted(allz()); assert com0==len(list(root.iter(W+'commentReference'))); print('Zotero',len(z0),'Kommentare',com0)
with zipfile.ZipFile(OUT,'w',zipfile.ZIP_DEFLATED) as o:
    for i in z.infolist():
        if i.is_dir(): continue
        d=etree.tostring(root,xml_declaration=True,encoding='UTF-8',standalone=True) if i.filename=='word/document.xml' else new.get(i.filename) or z.read(i.filename)
        o.writestr(i,d)
