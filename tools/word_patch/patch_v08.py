"""v0.7 (vom User, mit zwei CAD-Bildern im Anhang) -> v0.8: 5.6 Gemini/Mehrdeutigkeit, 5.7 Überladung + menschliche Fehler + Abb. 5.5 (Beispiele), 5.9."""
import sys,re,copy,zipfile
sys.path.insert(0,'/home/claude/repoma/tools/word_build'); import build as B
from lxml import etree
W='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'; X='{http://www.w3.org/XML/1998/namespace}space'
SRC,OUT,IMG=sys.argv[1:4]; z=zipfile.ZipFile(SRC); root=etree.fromstring(z.read('word/document.xml')); body=root.find(W+'body')
NS=' '.join(f'xmlns:{k}="{v}"' for k,v in root.nsmap.items() if k)
frag=lambda x:list(etree.fromstring(f'<x {NS}>{x}</x>'.encode()))
txt=lambda e:''.join(t.text or '' for t in e.iter(W+'t'))
zot=lambda:[i.text for i in root.iter(W+'instrText') if 'ZOTERO' in (i.text or '')]
z0=zot(); md=open('/home/claude/repoma/thesis/chapter_5_R3.md').read().split('\n')
def ml(s):
    c=[l for l in md if l.startswith(s)]; assert len(c)==1,(s,len(c)); return c[0]
def find(s):
    c=[p for p in body if p.tag==W+'p' and txt(p).startswith(s) and 'verzeichnis' not in (p.find(f'{W}pPr/{W}pStyle').get(W+'val') if p.find(f'{W}pPr/{W}pStyle') is not None else '')]; assert len(c)==1,(s,len(c)); return c[0]
def rep(p,a,b):
    ts=list(p.iter(W+'t')); full=''.join(t.text or '' for t in ts); assert full.count(a)==1,(a,full.count(a)); s=full.index(a); e=s+len(a); pos=0; f=True
    for t in ts:
        x=t.text or ''; q0,pos=pos,pos+len(x); l,r=max(s,q0),min(e,pos)
        if l<r: t.text=x[:l-q0]+(b if f else '')+x[r-q0:]; f=False; t.set(X,'preserve')
def newp(ref,text):
    n=copy.deepcopy(ref); 
    for k in list(n.attrib): del n.attrib[k]
    ts=list(n.iter(W+'t')); ts[0].text=text; ts[0].set(X,'preserve'); [setattr(t,'text','') for t in ts[1:]]; return n
plain=find('The pairwise comparisons between the five'); assert not list(plain.iter(W+'fldChar'))
plain.addnext(newp(plain,ml('The two Gemini models also differed')))
pc=find('The primary causes are shown'); new=ml('The primary causes are shown'); ts=list(pc.iter(W+'t')); assert not list(pc.iter(W+'fldChar')); ts[0].text=new; ts[0].set(X,'preserve'); [setattr(t,'text','') for t in ts[1:]]
find('Most errors therefore arose').addnext(newp(plain,ml('Probable causes of the human errors')))
tb=find('[To be written.]'); last=tb
for s in ('This chapter evaluated the LLM-based','Over ten runs with P3 (RQ2)','Most LLM errors resulted from'): n=newp(plain,ml(s)); last.addnext(n); last=n
body.remove(tb)
rep(find('Gemini 2.5 Pro reached the highest accuracy (Table 5.4'),'Figure 5.5','Figure 5.6')
# Abb. 5.4 hinter den Ursachen-Absatz, danach neue Abb. 5.5
c54=find('Figure 5.4: Primary'); i54=c54.getprevious(); assert i54.find('.//'+W+'drawing') is not None
pc.addnext(i54); i54.addnext(c54)
c55=find('Figure 5.5: Cost per assembly'); cap=copy.deepcopy(c54)
for k in list(cap.attrib): del cap.attrib[k]
for e in list(cap): 
    if e.tag in (W+'bookmarkStart',W+'bookmarkEnd'): cap.remove(e)
def num(p,v):
    seen=0; st=None
    for r in p.iter(W+'r'):
        i=r.find(W+'instrText')
        if i is not None and 'SEQ' in i.text: st='s'
        c=r.find(W+'fldChar')
        if c is not None and st and c.get(W+'fldCharType')=='separate': st='v'
        elif c is not None and c.get(W+'fldCharType')=='end' and st=='v': st=None
        elif st=='v':
            t=r.find(W+'t')
            if t is not None: t.text=v if not seen else ''; seen+=1
    assert seen,txt(p)
num(c55,'6'); num(cap,'5'); rep(cap,'Primary causes of misclassification (number of assemblies, n = 77)','Examples of misclassified assemblies')
B.IMGS.clear(); im=B.image(IMG,14.0).replace('rIdNew1','rIdEx1')
im=frag(im)[0]; c54.addnext(im); im.addnext(cap)
# Bilder im Anhang entfernen
E=[p for p in body if p.tag==W+'p' and p.find('.//'+W+'drawing') is not None]; assert not txt(E[-1]) and not txt(E[-2]); rid=[]
for p in E[-2:]:
    rid+=[b.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed') for b in p.iter('{http://schemas.openxmlformats.org/drawingml/2006/main}blip')]
    if p.find('.//'+W+'sectPr') is None: body.remove(p)
    else: [p.remove(r) for r in p.findall(W+'r')]
print('entfernt',rid); assert z0==zot(); print('Zotero',len(z0),'unverändert')
R=z.read('word/_rels/document.xml.rels').decode(); drop=[]
for r in rid:
    m=re.search(rf'<Relationship [^>]*Id="{r}"[^>]*/>',R); drop.append('word/'+re.search('Target="([^"]+)"',m.group(0)).group(1)); R=R.replace(m.group(0),'')
R=R.replace('</Relationships>','<Relationship Id="rIdEx1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/examples_5_5.png"/></Relationships>')
with zipfile.ZipFile(OUT,'w',zipfile.ZIP_DEFLATED) as o:
    for it in z.infolist():
        if it.is_dir() or it.filename in drop: continue
        o.writestr(it, etree.tostring(root,xml_declaration=True,encoding='UTF-8',standalone=True) if it.filename=='word/document.xml' else R if it.filename=='word/_rels/document.xml.rels' else z.read(it.filename))
    o.write(IMG,'word/media/examples_5_5.png')
