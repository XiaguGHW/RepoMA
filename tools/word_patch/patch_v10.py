"""v0.9 (bzw. neueste Word-Datei des Users) -> v1.0: Kapitel 6, Abschnitt 1.4, Abb. 1.1 und 6.1, Verzeichnisse.
Aufruf: patch_v10.py SRC OUT [Seitenverschiebung nach Kap. 6]. Zotero: vorhandene Felder bleiben; Zitate in 6.2 sind Kopien der Felder aus 2.x mit neuer citationID."""
import sys,re,copy,zipfile,json,random,string
from lxml import etree
from PIL import Image
T='/home/claude/repoma/thesis/'
W='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'; X='{http://www.w3.org/XML/1998/namespace}space'
SRC,OUT=sys.argv[1:3]; PAGES=json.loads(sys.argv[3]) if len(sys.argv)>3 else {}
z=zipfile.ZipFile(SRC); root=etree.fromstring(z.read('word/document.xml')); body=root.find(W+'body')
random.seed(6)
txt=lambda e:''.join(t.text or '' for t in e.iter(W+'t'))
def sty(p):
    s=p.find(f'{W}pPr/{W}pStyle'); return s.get(W+'val') if s is not None else ''
zot=lambda:[i.text for i in root.iter(W+'instrText') if 'ZOTERO' in (i.text or '')]
z0=zot()
def find(s,style=None):
    c=[p for p in body if p.tag==W+'p' and txt(p).startswith(s) and 'verzeichnis' not in sty(p).lower() and (style is None or sty(p)==style)]
    assert len(c)==1,(s,len(c)); return c[0]
def rep(p,a,b):
    ts=list(p.iter(W+'t')); full=''.join(t.text or '' for t in ts); assert full.count(a)==1,(a,full.count(a)); s=full.index(a); e=s+len(a); pos=0; f=True
    for t in ts:
        x=t.text or ''; q0,pos=pos,pos+len(x); l,r=max(s,q0),min(e,pos)
        if l<r: t.text=x[:l-q0]+(b if f else '')+x[r-q0:]; f=False; t.set(X,'preserve')
E=etree.SubElement
def run(p,t,bold=False,hl=False):
    r=E(p,W+'r'); rp=E(r,W+'rPr')
    if bold: E(rp,W+'b')
    if hl: E(rp,W+'highlight').set(W+'val','yellow')
    E(rp,W+'lang').set(W+'val','en-US')
    x=E(r,W+'t'); x.text=t; x.set(X,'preserve')
def newpara():
    p=etree.Element(W+'p'); E(E(E(p,W+'pPr'),W+'rPr'),W+'lang').set(W+'val','en-US'); return p
# --- vorhandene Zotero-Felder als Vorlagen
F={}
for p in body.iter(W+'p'):
    cur=None;d=0
    for r in p.findall(W+'r'):
        c=r.find(W+'fldChar'); ty=c.get(W+'fldCharType') if c is not None else None
        if ty=='begin':
            d+=1
            if d==1: cur=[]
        if cur is not None: cur.append(r)
        if ty=='end':
            d-=1
            if d==0:
                ins=''.join(i.text or '' for q in cur for i in q.iter(W+'instrText'))
                if 'ZOTERO_ITEM' in ins:
                    m=json.loads(ins[ins.index('{'):ins.rindex('}')+1])
                    key=(''.join(txt(q) for q in cur),tuple(c['itemData']['author'][0].get('family','') for c in m['citationItems'] if c['itemData'].get('author')))
                    F.setdefault(key,cur)
                cur=None
def zfield(p,vis,authors):
    k=[f for f in F if f[0]==vis and f[1]==authors]; assert k,(vis,authors,[f for f in F if f[0]==vis])
    rs=[copy.deepcopy(r) for r in F[k[0]]]
    new=''.join(random.choice(string.ascii_letters+string.digits) for _ in range(8)); n=0
    for r in rs:
        for i in r.iter(W+'instrText'):
            i.text,m=re.subn(r'("citationID":")[^"]+"',r'\g<1>'+new+'"',i.text or ''); n+=m
        for l in r.findall(W+'lastRenderedPageBreak'): r.remove(l)
        p.append(r)
    assert n==1,n
CIT=[('Meltzer et al. ','(2024)',('Meltzer',)),('Elhambakhsh et al. ','(2025)',('Elhambakhsh',)),('Grandi and Riquelme ','(2025)',('Grandi',)),
     ('Gao et al. ','(2026)',('Gao',)),('Liu et al. ','(2026)',('Liu',)),('','(Beyer et al., 2020; Shankar et al., 2020)',('Beyer','Shankar')),('','(Plank, 2022)',('Plank',))]
def text(p,s):
    m=re.match(r'\*\*(.+?)\*\*',s)
    if m: run(p,m.group(1),True); s=s[m.end():]
    while s:
        h=[(s.index(a+v)+len(a),v,k) for a,v,k in CIT if a+v in s]
        if not h: run(p,s); break
        i,v,k=min(h); run(p,s[:i]); zfield(p,v,k); s=s[i+len(v):]
# --- 1.4 und Abb. 1.1
md1=open(T+'chapter_1_alternating_sentences.md').read()
new=re.search(r'Finally, Chapter 6 .*',md1).group(0)
rep(find('Figure 1.1 outlines'),'Finally, Chapter 6 brings the results together, answers the research questions, and discusses the limitations and the implications for practice.',new)
# --- Kapitel 6
bid=max(int(b.get(W+'id')) for b in root.iter(W+'bookmarkStart'))+1; toc=[]; lof=[]
def mark(p,first):
    global bid
    for e in list(p):
        if e.tag in (W+'bookmarkStart',W+'bookmarkEnd'): p.remove(e)
    n=f'_Toc2491{40000+bid}'; a=etree.Element(W+'bookmarkStart'); a.set(W+'id',str(bid)); a.set(W+'name',n); p.insert(1,a)
    b=E(p,W+'bookmarkEnd'); b.set(W+'id',str(bid)); bid+=1; return n
def clean(p):
    for k in list(p.attrib): del p.attrib[k]
    for r in p.iter(W+'r'):
        for l in r.findall(W+'lastRenderedPageBreak'): r.remove(l)
    return p
H2=find('Summary','berschrift2'); H3=find('Annotation Time','berschrift3'); CAP=find('Figure 5.5: Examples'); IM=CAP.getprevious()
h1=find('Evaluierung der Ergebnisse','berschrift1'); rep(h1,'Evaluierung der Ergebnisse','Discussion and Conclusion')
def heading(ref,t):
    p=clean(copy.deepcopy(ref)); ts=list(p.iter(W+'t')); ts[0].text=t; [setattr(q,'text','') for q in ts[1:]]; toc.append((t,sty(ref),mark(p,1))); return p
def caption(num,t):
    p=clean(copy.deepcopy(CAP)); vals=['6',num]; st=None
    for r in p.iter(W+'r'):
        c=r.find(W+'fldChar')
        if c is not None: st=c.get(W+'fldCharType')=='separate'
        elif st and r.find(W+'t') is not None: r.find(W+'t').text=vals.pop(0); st=False
    assert not vals; rep(p,': Examples of misclassified assemblies',': '+t); lof.append((f'Figure 6.{num}: {t}',mark(p,1))); return p
def image(path,rid,cx):
    p=clean(copy.deepcopy(IM)); w,h=Image.open(path).size; cy=int(cx*h/w)
    for e in p.iter():
        q=etree.QName(e).localname
        if q in('extent','ext') and e.get('cx'): e.set('cx',str(cx)); e.set('cy',str(cy))
        if q in('docPr','cNvPr'): e.set('id','961'); e.set('name','Figure 6.1')
        if q=='docPr': e.set('descr','Workflow of the Bosch Assembly Assistant')
        if q=='blip': e.set('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed',rid)
    return p
def shot():
    p=newpara(); pp=p.find(W+'pPr'); pp.insert(0,etree.Element(W+'keepNext')); j=etree.Element(W+'jc'); j.set(W+'val','center'); pp.insert(1,j)
    run(p,'[Screenshot: result of a classification]',hl=True); return p
out=[]; skip=False; pend=[]
for l in open(T+'chapter_6.md').read().split('\n')[1:]:
    l=l.strip()
    if l.startswith('## 待确认'): break
    m=re.match(r'(##+) [\d.]+ ([^|]+)',l)
    if m:
        out+=pend; pend=[]; skip=False; out.append(heading(H2 if m[1]=='##' else H3,m[2].strip())); continue
    if l.startswith('（以下为素材'): skip=True
    if skip or not l or re.search('[\u4e00-\u9fff]',l) or l.startswith(('>','- ','*Figure')): continue
    if l.startswith('!['): out+=[image(T+'figures/fig_6_1_assistant_workflow.png','rIdF61',5760000),caption('1','Workflow of the Bosch Assembly Assistant')]; continue
    p=newpara(); text(p,l); out.append(p)
    if l.startswith('**Classification and questions'): out+=[shot(),caption('2','Result of a classification in the Bosch Assembly Assistant')]
at=h1
for p in out: at.addnext(p); at=p
n=at.getnext()
while n is not None and n.tag==W+'p' and not txt(n) and n.find('.//'+W+'sectPr') is None and sty(n)=='':
    k=n.getnext(); body.remove(n); n=k
# --- Verzeichnisse (Seitenzahlen vorläufig; F9 in Word)
def entry(pref,anchor=None):
    c=[p for p in body if 'verzeichnis' in sty(p).lower() and txt(p).startswith(pref)]; assert len(c)==1,(pref,len(c)); return c[0]
def mk(ref,label,title,name,page):
    p=clean(copy.deepcopy(ref)); h=p.find(W+'hyperlink'); old=h.get(W+'anchor'); h.set(W+'anchor',name)
    for i in p.iter(W+'instrText'): i.text=i.text.replace(old,name)
    ts=list(p.iter(W+'t')); vals=([label] if label else [])+[title,str(page)]; assert len(ts)==len(vals),[t.text for t in ts]
    for t,v in zip(ts,vals): t.text=v
    return p
e6=entry('6Evaluierung'); rep(e6,'Evaluierung der Ergebnisse','Discussion and Conclusion')
r2,r3=entry('5.9Summary'),entry('4.5.3Annotation'); at=e6; a=b=0
for t,s,nm in toc:
    if s=='berschrift2': a+=1; b=0; lab=f'6.{a}'; ref=r2
    else: b+=1; lab=f'6.{a}.{b}'; ref=r3
    p=mk(ref,lab,t,nm,PAGES.get(lab,'0')); at.addnext(p); at=p
capn=mark(CAP,1) ; o55=entry('Figure 5.5: Cost'); ex=mk(o55,None,'Figure 5.5: Examples of misclassified assemblies',capn,PAGES.get('F5.5','0')); o55.addprevious(ex); rep(o55,'Figure 5.5','Figure 5.6'); at=o55
for t,nm in lof: p=mk(o55,None,t,nm,PAGES.get('F'+t[7:10],'0')); at.addnext(p); at=p
for pref,pg in PAGES.get('shift',{}).items():
    ts=[t for t in entry(pref).iter(W+'t')]; ts[-1].text=str(pg)
z1=zot(); it=iter(z1); assert all(x in it for x in z0),'Zotero-Felder verändert'; print('Zotero',len(z0),'->',len(z1))
R=z.read('word/_rels/document.xml.rels').decode().replace('</Relationships>','<Relationship Id="rIdF61" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/fig_6_1.png"/></Relationships>')
i11=[p for p in body if p.tag==W+'p' and txt(p).startswith('Figure 1.1: Structure') and sty(p)=='Beschriftung'][0].getprevious()
rid=[e.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed') for e in i11.iter() if etree.QName(e).localname=='blip'][0]
rel=[m for m in re.findall(r'<Relationship [^>]*/>',R) if f'Id="{rid}"' in m][0]; f11='word/'+re.search('Target="([^"]+)"',rel)[1]
with zipfile.ZipFile(OUT,'w',zipfile.ZIP_DEFLATED) as o:
    for i in z.infolist():
        if i.is_dir(): continue
        d={'word/document.xml':lambda:etree.tostring(root,xml_declaration=True,encoding='UTF-8',standalone=True),'word/_rels/document.xml.rels':lambda:R,f11:lambda:open(T+'figures/fig_1_1_structure.png','rb').read()}.get(i.filename,lambda:z.read(i.filename))()
        o.writestr(i,d)
    o.write(T+'figures/fig_6_1_assistant_workflow.png','word/media/fig_6_1.png')
