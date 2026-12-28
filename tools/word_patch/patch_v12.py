"""Word v1.1 + Liste thesis/Word_offene_Aenderungen.md (1-26) -> v1.2. Aufruf: patch_v12.py SRC OUT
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
# 5.1, 5.4 (Nr. 1, 4)
rep(find('A separate request was submitted'),'extracted by OCR from all','extracted from all')
rep(find('Of the 214 incorrect'),'The reasoning of these classifications suggests','The justifications of these classifications suggest')
# 5.7 (2, 3, 5, 7-16)
settext(find('For all five configurations, Combined unit'),M('For all five configurations, Combined unit'))
settext(find('To find out why the LLMs'),M('To find out why the LLMs'))
p=find('The primary causes are shown'); settext(p,M('The primary causes are shown')); after(p,M('Information overload (12'))
p=find('The gantry test was misapplied'); settext(p,M('The gantry test was misapplied')); after(p,M('In the remaining six assemblies'))
settext(find('Most errors therefore arose'),M('Most errors therefore arose'))
# 5.8 (17-19, 22, 23, 25)
c=find('The cost of the LLM-based'); c.addprevious(clone(c,M('Besides accuracy, the cost'))); settext(c,M('The cost of the LLM-based'))
i=find('The number of input tokens'); settext(i,M('The number of input tokens')); o=after(i,M('The number of output tokens')); after(o,M('The cost depends not only'))
g=find('Gemini 2.5 Pro reached the highest'); settext(g,M('Figure 5.6 compares the cost'))
settext(find('The processing time was recorded'),M('Besides the cost, the processing'))
t0=find('Table 5.6: Mean token'); tb=t0.getnext(); assert tb.tag==W+'tbl'; nt=tb.getnext(); assert txt(nt).startswith('Note: Token usage')
at=c
for e in (t0,tb,nt): at.addnext(e); at=e
fc=find('Figure 5.6: Cost per'); fi=fc.getprevious(); assert any(x.tag.endswith('}blip') for x in fi.iter())
g.addnext(fi); fi.addnext(fc)
# 5.9 (26)
for s_ in('This chapter evaluated the LLM','Most LLM errors resulted'): settext(find(s_),M(s_))
settext(find('Over ten runs with P3 (RQ2)'),M('Over ten runs with P3,'))
# 6.3 (6, 21)
e=find('Experiments.'); n=next(l for l in md6 if l.startswith('**Experiments.**')); a='attributed to the file format alone (Section 5.4).'
new_=n[n.index(a)+len(a):n.index(' The causes of the LLM errors')]; rep(e,a,a+new_)
rep(e,'partly from the reasoning of the models','partly from the justifications given by the models'); rep(e,'Such reasoning can be','Such justifications can be'); rep(e,'compared the reasoning with the documentation','compared the justifications with the documentation')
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
yellow(e,'(Google Cloud, 2026)')
# Anhang B (20)
ob='DeepSeek-V4-Flash was used without reasoning mode, while Gemini 2.5 Pro and GPT-5.5 generated reasoning tokens with their default settings.'
l=next(x for x in mdB if x.startswith('Each assembly was classified')); nb=l[l.index('All models were used with'):l.index(' The system prompt was cached')]
rep(find('Each assembly was classified in a separate'),ob,nb)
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
picture('Figure 5.4: Primary',T+'figures/fig_5_4_error_causes.png',16.5,'Primary causes of misclassification')
O,N=txt(fc)[len('Figure 5.6: '):],'Cost per assembly and accuracy of the configurations'
rep(fc,O,N)
def ent(s):
    c=[p for p in body if 'erzeichnis' in sty(p) and txt(p).startswith(s)]; assert len(c)==1,(s,len(c)); return c[0]
rep(ent('Figure 5.6'),O,N)
assert sorted(z0)==sorted(allz()); assert com0==len(list(root.iter(W+'commentReference'))); print('Zotero',len(z0),'Kommentare',com0)
with zipfile.ZipFile(OUT,'w',zipfile.ZIP_DEFLATED) as o:
    for i in z.infolist():
        if i.is_dir(): continue
        d=etree.tostring(root,xml_declaration=True,encoding='UTF-8',standalone=True) if i.filename=='word/document.xml' else new.get(i.filename) or z.read(i.filename)
        o.writestr(i,d)
