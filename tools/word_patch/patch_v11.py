"""Aktuelles Word der Userin (27.12.) + Liste thesis/Word_offene_Aenderungen.md -> v1.1. Aufruf: patch_v11.py SRC OUT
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
# 4.2, 4.5.3
rep(find('Assemblies were eligible for selection'),' The second batch was compiled with a specified number of assemblies per class to improve the balance among classes in the overall dataset.','')
rep(find('Valid annotation times were'),'(Appendix E)','(Figure E.1)')
# 5.2
settext(find('The reference labels used in'),M('The reference labels used in'))
p=find('The final review covered'); settext(p,M('The final review, which').replace('Fastabend et al. (2027)','Fastabend et al. §§')); split_insert(p,'§§',cite())
rep(find('According to the final reference, 105'),'listed in Appendix E.','listed in Table E.1.')
settext(find('The main metric is'),M('The main metric is'))
settext(find('With 185 assemblies, the results'),M('The results are based on a selection'))
settext(find('Differences between two configurations, or'),M('Differences between two configurations, or'))
# 5.3, 5.4
settext(find('Because prompt design can'),M('Because prompt design can'))
settext(find('Table 5.2 shows the accuracy of'),M('Table 5.2 shows the accuracy of'))
cell(find('Table 5.2: Accuracy'),'94.2','94.1')
settext(find('The mean accuracy across the six'),M('The mean accuracy across the six'))
settext(find('The input representation specifies'),M('The input representation specifies'))
settext(find('To examine how much the models gain'),M('To examine how much the models gain'))
# 5.5
p=find('The configurations run ten times'); p.addnext(clone(p,M('Claude Opus 4.8, which was run only once'))); settext(p,M('The results in Sections 5.3 and 5.4'))
c=find('Table 5.4: Results'); TO,TN='Results of the configurations with ten runs and of the human annotators (%, 185 assemblies)','Accuracy and macro-averaged metrics of the configurations with ten runs and of the human annotators (%)'; rep(c,TO,TN)
settext(find('Note: All, Unambiguous, Ambiguous'),M('Note: ± standard deviation'))
p=find('The variation between runs was'); p.addnext(clone(p,M('A stable accuracy does not'))); settext(p,M('The variation between runs was'))
# 5.6
settext(find('The 1,146 judgments'),M('The 1,146 judgments'))
settext(find('Table 5.5 shows the differences'),M('Table 5.5 shows the differences'))
settext(find('Note: Mean accuracy of the configuration over'),M('Note: 95 % BCa intervals in brackets.'))
settext(find('The pairwise comparisons between'),M('In addition, the five configurations'))
# 5.7
p=find('The misclassifications examined'); settext(p,M('The previous sections showed'))
f=find('Figure 5.3 shows the confusion'); f.addnext(clone(f,M('For all five configurations, Combined unit'))); settext(f,M('The confusion matrices in Figure 5.3'))
settext(find('Note: Rows show the reference'),M('Note: MAS: Multi-axis'))
q=find('The primary causes are shown'); q.addprevious(clone(q,M('To find out why the LLMs'))); settext(q,M('The primary causes are shown'))
settext(find('The gantry test was misapplied'),M('The gantry test was misapplied'))
# 5.8
rep(find('The processing time was recorded'),'durations of the runs in Appendix E','durations of the runs in Table E.7')
# Anhang B.3, E.3, E.5
b=lambda s:re.sub(r'\*\*|^- ','',M('- **'+s,mdB)).strip()

for st,k in(('PDF: all PDF files','PDF:'),('Image: the same documents','Image:')):
    q=find(st); full=txt(q); i=len(k); rep(q,full[i:],b(k)[i:])   # fettes Label bleibt
rep(find('Text: the text of all PDF'),'The additional PDF with the screenshots was skipped','The PDF file with the screenshots was skipped')
cell(find('Table E.2: Accuracy'),'94.2','94.1')
h=find('E.5 Significance of the Differences'); ref=find('The final review'); h.addnext(clone(find('Most errors therefore arose'),M('The bootstrap resamples were drawn separately')))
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
picture('Figure 5.1: Development',T+'figures/fig_5_1_reference_development.png',16.5,'Establishment of the final reference')
picture('Figure 5.2: Accuracy',T+'figures/fig_5_2_accuracy_ci.png',16.0,'Accuracy of the five configurations and of the human annotators')
picture('Figure 5.5: Examples','/tmp/cad/fig_5_5_examples_ohne_nr.png',14.0,'Examples of misclassified assemblies')
c=find('Figure 5.1: Development'); rep(c,'Development of the reference labels','Establishment of the final reference §§'); split_insert(c,'§§',cite('based on '))
A2,B2=' (mean over ten runs) and of the human annotators with 95 % BCa intervals; grey band: interval of the human annotators',' and of the human annotators with 95 % BCa intervals'
rep(find('Figure 5.2: Accuracy'),A2,B2)
# Verzeichnisse
def ent(s): 
    c=[p for p in body if 'erzeichnis' in sty(p) and txt(p).startswith(s)]; assert len(c)==1,(s,len(c)); return c[0]
rep(ent('Figure 5.1'),'Development of the reference labels','Establishment of the final reference (based on Fastabend et al., 2027)'); rep(ent('Figure 5.2'),A2,B2); rep(ent('Table 5.4'),TO,TN)
z1=allz(); it=iter(z1); key=lambda s:s
c0,c1=sorted(z0),sorted(z1)
for x in c0: c1.remove(x)
print('Zotero',len(z0),'->',len(z1),'neu:',len(c1)); assert len(c1)==2
assert com0==len(list(root.iter(W+'commentReference')))
with zipfile.ZipFile(OUT,'w',zipfile.ZIP_DEFLATED) as o:
    for i in z.infolist():
        if i.is_dir(): continue
        d=etree.tostring(root,xml_declaration=True,encoding='UTF-8',standalone=True) if i.filename=='word/document.xml' else new.get(i.filename) or z.read(i.filename)
        o.writestr(i,d)
