"""Ausrichtung: Literaturverzeichnis, Überschriften, Tabellenzellen und Titel linksbündig; Anhang D auf neuer Seite. Text/Felder unverändert."""
import sys,re,zipfile
from lxml import etree
W='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
z=zipfile.ZipFile(sys.argv[1]); s=z.read('word/styles.xml').decode(); root=etree.fromstring(z.read('word/document.xml')); body=root.find(W+'body')
def st(i,f):
    global s
    m=re.search(rf'<w:style [^>]*w:styleId="{i}".*?</w:style>',s,re.S); assert m,i; s=s.replace(m.group(0),f(m.group(0)))
ORD=['pStyle','keepNext','keepLines','pageBreakBefore','framePr','widowControl','numPr','suppressLineNumbers','pBdr','shd','tabs','suppressAutoHyphens','kinsoku','wordWrap','overflowPunct','topLinePunct','autoSpaceDE','autoSpaceDN','bidi','adjustRightInd','snapToGrid','spacing','ind','contextualSpacing','mirrorIndents','suppressOverlap','jc','textDirection','textAlignment','textboxTightWrap','outlineLvl','divId','cnfStyle','rPr','sectPr','pPrChange']
def setp(ppr,tag,**a):
    e=ppr.find(W+tag)
    if e is None:
        e=etree.Element(W+tag); k=ORD.index(tag); pos=0
        for n,c in enumerate(ppr):
            if ORD.index(etree.QName(c).localname)<k: pos=n+1
        ppr.insert(pos,e)
    for x,v in a.items(): e.set(W+x,v)
def sty(x,jc=True,sp=None,noh=False):
    pre='<x xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" xmlns:w14="u:w14">'
    r=etree.fromstring((pre+re.sub(r' (?!w:)[a-z0-9]+:[A-Za-z]+="[^"]*"','',x)+'</x>').encode())[0]; p=r.find(W+'pPr')
    assert p is not None
    setp(p,'jc',val='left')
    if sp: setp(p,'spacing',**sp)
    if noh: setp(p,'suppressAutoHyphens')
    return re.sub(r' xmlns:\w+="[^"]*"','',etree.tostring(r).decode())
for h in ('berschrift1','berschrift2','berschrift3'): st(h,lambda x:sty(x,noh=True))
st('Literaturverzeichnis',lambda x:sty(x,sp=dict(after='120',line='264',lineRule='auto')))
txt=lambda e:''.join(t.text or '' for t in e.iter(W+'t'))
f0=[i.text for i in root.iter(W+'instrText')]; t0=txt(root)
def ppr(p):
    x=p.find(W+'pPr')
    if x is None: x=etree.Element(W+'pPr'); p.insert(0,x)
    return x
SR=etree.fromstring(z.read('word/styles.xml')); SD={x.get(W+'styleId'):x for x in SR.iter(W+'style')}
def rjc(i):
    while i in SD:
        j=SD[i].find(f'{W}pPr/{W}jc')
        if j is not None: return j.get(W+'val')
        b=SD[i].find(W+'basedOn'); i=b.get(W+'val') if b is not None else None
    return None
n=0
for t in body.iter(W+'tbl'):
    for p in t.iter(W+'p'):
        x=p.find(W+'pPr'); j=x.find(W+'jc') if x is not None else None
        if j is None and (x is None or x.find(W+'pStyle') is None or rjc(x.find(W+'pStyle').get(W+'val'))=='both') or j is not None and j.get(W+'val')=='both': setp(ppr(p),'jc',val='left'); n+=1
bib=0
for p in body.iter(W+'p'):
    x=p.find(W+'pPr'); y=x.find(W+'pStyle') if x is not None else None
    if y is not None and y.get(W+'val')=='Literaturverzeichnis':
        for k in ('jc','spacing'):
            e=x.find(W+k)
            if e is not None: x.remove(e)
        bib+=1
    if txt(p).startswith('Machine Learning Experimente zur'): setp(ppr(p),'jc',val='left')
    if y is not None and y.get(W+'val')=='berschrift2' and txt(p).startswith('Appendix D'): setp(x,'pageBreakBefore')
assert f0==[i.text for i in root.iter(W+'instrText')] and t0==txt(root); print('Tabellenabsätze',n,'Literatur',bib)
with zipfile.ZipFile(sys.argv[2],'w',zipfile.ZIP_DEFLATED) as o:
    for it in z.infolist():
        if not it.is_dir(): o.writestr(it, s.encode() if it.filename=='word/styles.xml' else etree.tostring(root,xml_declaration=True,encoding='UTF-8',standalone=True) if it.filename=='word/document.xml' else z.read(it.filename))
