"""v1.3 mit Bild 6.2 der Nutzerin -> v1.4: Teilenummer im Bild abgedeckt, 20 Kommentare vom 28.12. uebernommen."""
import zipfile,copy,io,re
from lxml import etree
from PIL import Image,ImageDraw
W='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}';W14='{http://schemas.microsoft.com/office/word/2010/wordml}';X='{http://www.w3.org/XML/1998/namespace}space'
R='{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
zs=zipfile.ZipFile('src.docx');zf=zipfile.ZipFile('/tmp/fa/fa.docx')
new={}
root=etree.fromstring(zs.read('word/document.xml'));fr=etree.fromstring(zf.read('word/document.xml'))
tx=lambda p:''.join(t.text or '' for t in p.iter(W+'t'))
zot=lambda:sorted(i.text for i in root.iter(W+'instrText') if 'ADDIN ZOTERO' in(i.text or ''))
z0=zot(); T0=[tx(p) for p in root.iter(W+'p')]
# --- comments
C={c.get(W+'id'):c for c in etree.fromstring(zf.read('word/comments.xml')) if c.get(W+'date')>'2026-12-28' and 'Fastabend' in c.get(W+'author')}
assert len(C)==20
parts={n:etree.fromstring(zs.read(f'word/{n}.xml')) for n in('comments','commentsExtended','commentsIds','commentsExtensible')}
fp={n:etree.fromstring(zf.read(f'word/{n}.xml')) for n in parts}
have={p.get(W14+'paraId') for p in parts['comments'].iter(W+'p')}|{p.get(W14+'paraId') for p in root.iter(W+'p')}
def attr(e,n): return next((v for k,v in e.attrib.items() if k.endswith('}'+n)),None)
dhave={attr(e,'durableId') for e in parts['commentsIds']}
nid=max(int(c.get(W+'id')) for c in parts['comments'])+1
FP=list(fr.iter(W+'p'));SP=[p for p in root.iter(W+'p')]
def nxt(P,i):
    return next(tx(q) for q in P[i+1:] if tx(q))
def locate(cid):
    for i,p in enumerate(FP):
        s=[e for e in p.iter(W+'commentRangeStart') if e.get(W+'id')==cid]
        if s:
            pos=0;a=b=None
            for e in p.iter():
                if e is s[0]: a=pos
                elif e.tag==W+'commentRangeEnd' and e.get(W+'id')==cid: b=pos
                elif e.tag==W+'t': pos+=len(e.text or '')
            return i,p,a,b
    raise Exception(cid)
def boundary(p,pos,end):
    """gibt (run, 'before'/'after') zurueck; splittet Runs; nie innerhalb eines Feldes"""
    q=0;depth=0;begin=None;runs=p.findall(W+'r')
    for r in runs:
        f=r.find(W+'fldChar');ty=f.get(W+'fldCharType') if f is not None else None
        if ty=='begin':
            depth+=1
            if depth==1: begin=r
        n=len(''.join(t.text or '' for t in r.findall(W+'t')))
        hit= n and ((q<pos<=q+n) if end else (q<=pos<q+n))
        if hit:
            if depth:
                if not end: return begin,'before'
                k=runs.index(r)
                for r2 in runs[k:]:
                    f2=r2.find(W+'fldChar')
                    if f2 is not None and f2.get(W+'fldCharType')=='end': return r2,'after'
            o=pos-q
            if o in(0,n): return r,('before' if o==0 else 'after')
            ts=r.findall(W+'t'); assert len(ts)==1
            r2=copy.deepcopy(r)
            for x in list(r2):
                if x.tag not in(W+'rPr',W+'t'): r2.remove(x)
            s=ts[0].text; ts[0].text=s[:o]; ts[0].set(X,'preserve'); t2=r2.find(W+'t'); t2.text=s[o:]; t2.set(X,'preserve'); r.addnext(r2)
            return r,'after'
        q+=n
        if ty=='end': depth-=1
    raise Exception('pos')
refrun=copy.deepcopy(next(r for r in root.iter(W+'r') if r.find(W+'commentReference') is not None))
order=sorted(C,key=lambda c:int(c))
for cid in order:
    i,p,a,b=locate(cid); t=tx(p)
    if t: cand=[q for q in SP if tx(q)==t and (q.getparent().tag==W+'body' or 1)]
    else:
        n=nxt(FP,i); cand=[SP[j] for j in range(len(SP)-1) if not tx(SP[j]) and any(e.tag.endswith('}blip') for e in SP[j].iter()) and nxt(SP,j)==n]
    assert len(cand)==1,(cid,t[:60],len(cand)); q=cand[0]
    c=copy.deepcopy(C[cid]); 
    for cp in c.iter(W+'p'):
        o=cp.get(W14+'paraId'); assert o and o not in have,o; have.add(o)
        for n,k in(('commentsExtended','paraId'),('commentsIds','paraId')):
            for e in fp[n]:
                if attr(e,k)==o:
                    parts[n].append(copy.deepcopy(e))
                    if n=='commentsIds':
                        d=attr(e,'durableId'); assert d not in dhave,d; dhave.add(d)
                        for g in fp['commentsExtensible']:
                            if attr(g,'durableId')==d: parts['commentsExtensible'].append(copy.deepcopy(g))
    c.set(W+'id',str(nid)); parts['comments'].append(c)
    S=etree.Element(W+'commentRangeStart');E=etree.Element(W+'commentRangeEnd')
    for x in(S,E): x.set(W+'id',str(nid))
    rr=copy.deepcopy(refrun); rr.find(W+'commentReference').set(W+'id',str(nid))
    if t:
        if b is None or b<=a: b=a+1 if a<len(t) else a
        e,w=boundary(q,b,True); (e.addnext(E) if w=='after' else e.addprevious(E)); E.addnext(rr)
        s,w=boundary(q,a,False); (s.addprevious(S) if w=='before' else s.addnext(S))
    else:
        rs=q.findall(W+'r'); rs[0].addprevious(S); rs[-1].addnext(E); E.addnext(rr)
    # Nachweis
    pos=0;act='';on=False
    for e in q.iter():
        if e is S: on=True
        elif e is E: on=False
        elif e.tag==W+'t' and on: act+=e.text or ''
    print(cid,'->',nid,'|',tx(C[cid])[:45],'| Anker:',act[:50] or '[Bild]')
    nid+=1
# --- Bild 6.2
im=Image.open(io.BytesIO(zs.read('word/media/image14.png'))).convert('RGB'); d=ImageDraw.Draw(im); d.rectangle((420,300,569,334),fill=(150,156,162))
w,h=im.size; m=22; o=Image.new('RGB',(w,h+2*m),'white'); o.paste(im,(0,m)); d=ImageDraw.Draw(o); d.rectangle((0,0,w-1,h+2*m-1),outline=(190,194,198),width=3); o.save('fig62.png'); w,h=o.size
new['word/media/image14.png']=open('fig62.png','rb').read()
for p in root.iter(W+'p'):
    if any(e.get(R+'embed')=='rId46' for e in p.iter() if e.tag.endswith('}blip')):
        cx=int(16.5*360000)
        for e in p.iter():
            n=etree.QName(e).localname
            if n in('extent','ext') and e.get('cx'): e.set('cx',str(cx)); e.set('cy',str(int(cx*h/w)))
            if n=='docPr': e.set('descr','Classification result in the Bosch Assembly Assistant')
A='Result of a classification in the Bosch Assembly Assistant';B=A+' (class names as in the German codebook; part number removed)'
k=0
for p in root.iter(W+'p'):
    if tx(p).startswith('Figure 6.2') and A in tx(p):
        ts=list(p.iter(W+'t')); full=tx(p); s=full.index(A);e=s+len(A);pos=0;f=True
        for t in ts:
            x=t.text or '';q0,pos=pos,pos+len(x);l,r=max(s,q0),min(e,pos)
            if l<r: t.text=x[:l-q0]+(B if f else '')+x[r-q0:];f=False;t.set(X,'preserve')
        k+=1
print('Bildunterschrift geaendert:',k)
assert zot()==z0; T1=[tx(p) for p in root.iter(W+'p')]; print('geaenderte Absaetze:',[(b[:90]) for a,b in zip(T0,T1) if a!=b]); assert len(T0)==len(T1)
for n,r in parts.items(): new[f'word/{n}.xml']=etree.tostring(r,xml_declaration=True,encoding='UTF-8',standalone=True)
new['word/document.xml']=etree.tostring(root,xml_declaration=True,encoding='UTF-8',standalone=True)
with zipfile.ZipFile('v14.docx','w',zipfile.ZIP_DEFLATED) as o:
    for i in zs.infolist():
        if not i.is_dir(): o.writestr(i,new.get(i.filename) or zs.read(i.filename))
print('Zotero',len(z0),'Kommentare',len(parts['comments']),[len(parts[n]) for n in parts],len(list(root.iter(W+'commentReference'))))
