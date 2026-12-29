"""v1.5-Stand (patch_v15 auf die neue Datei der Nutzerin) -> v1.6: Kommentare Jonas 28.12. in Kap. 1, 2, 4, 5. Aufruf: patch_v16.py SRC OUT
Texte aus den md-Dateien. Vorhandene Zotero-Felder werden verschoben; Quellen, die schon in der Datei zitiert sind, bekommen echte neue Felder; ganz neue Quellen sind gelb."""
import os
_s=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'patch_v15.py')).read(); exec(_s[:_s.index('# Abbildungen\nrels=')])
new={}; md2=open(T+'chapter_2_alternating_sentences.md').read().split('\n'); md1=open(T+'chapter_1_alternating_sentences.md').read().split('\n')
norm=lambda s:re.sub(r'\([^()]*\)',lambda m:m[0].replace('&','and') if re.search(r'\d{4}',m[0]) else m[0],s)
M2=lambda s:norm(M(s,md2))
# ---- Zotero
fld=lambda g:''.join(txt(r) for r in g)
def fj(g):
    f=''.join(i.text or '' for r in g for i in r.iter(W+'instrText')); a=f.index('{'); J,_=json.JSONDecoder().raw_decode(f[a:]); return J
items={}
for p in body.iter(W+'p'):
    for k,g in segs(p):
        if k=='f' and 'CSL_CITATION' in ''.join(i.text or '' for r in g for i in r.iter(W+'instrText')):
            for c in fj(g)['citationItems']: items.setdefault(c['itemData']['title'][:28],c)
def item(t):
    c=[v for k,v in items.items() if k.startswith(t)]; assert len(c)==1,(t,len(c)); return copy.deepcopy(c[0])
IT={'Pahl':'Grundlagen technischer','Artstein':'Inter-coder agreement','Hesse':'Grundlagen der Handhabung','Fa':'How would engineers use','ICED':'Accuracy, Ambiguity','Efron':'An Introduction to the Boots','Shahwan':'Functional restructuring'}
def run(t,rpr,it=False,yel=False):
    r=etree.Element(W+'r')
    if rpr is not None: r.append(copy.deepcopy(rpr))
    x=etree.SubElement(r,W+'t'); x.text=t; x.set(X,'preserve')
    pr=r.find(W+'rPr')
    if pr is None: pr=etree.Element(W+'rPr'); r.insert(0,pr)
    if it:
        i=0
        for k,y in enumerate(pr):
            if y.tag in(W+'rStyle',W+'rFonts',W+'b',W+'bCs'): i=k+1
        pr.insert(i,etree.Element(W+'i'))
    if yel:
        h=etree.Element(W+'highlight'); h.set(W+'val','yellow')
        later=[W+k for k in('u','effect','bdr','shd','fitText','vertAlign','rtl','cs','em','lang','eastAsianLayout','specVanish','oMath')]
        nx=next((k for k in pr if k.tag in later),None); pr.append(h) if nx is None else nx.addprevious(h)
    if len(pr)==0: r.remove(pr)
    return r
def texts(s_,rpr,yel=False):
    o=[]
    for q in re.split(r'(et al\.)',s_):
        if q: o.append(run(q,rpr,q=='et al.',yel))
    return o
nadd=0
def field(show,key,rpr,loc=None,label='page',sup=False,suffix=None):
    global nadd; nadd+=1
    c=item(IT[key]); [c.pop(k,None) for k in('locator','label','suppress-author','prefix','suffix')]
    if loc: c['locator']=loc; c['label']=label
    if sup: c['suppress-author']=True
    if suffix: c['suffix']=suffix
    J={'citationID':''.join(random.choice(string.ascii_letters+string.digits) for _ in range(8)),'properties':{'formattedCitation':show.replace('et al.','{\\i{}et al.}'),'plainCitation':show,'noteIndex':0},'citationItems':[c],'schema':'https://github.com/citation-style-language/schema/raw/master/csl-citation.json'}
    o=[]
    def fc(t):
        r=run('',rpr); r.remove(r.find(W+'t')); e=etree.SubElement(r,W+'fldChar'); e.set(W+'fldCharType',t); return r
    r=run('',rpr); r.remove(r.find(W+'t')); e=etree.SubElement(r,W+'instrText'); e.text=' ADDIN ZOTERO_ITEM CSL_CITATION '+json.dumps(J,ensure_ascii=False)+' '; e.set(X,'preserve')
    return [fc('begin'),r,fc('separate')]+texts(show,rpr)+[fc('end')]
# ---- Absaetze neu aufbauen
dropped=[]
def basepr(p):
    rs=[r for r in p.findall(W+'r') if r.find(W+'t') is not None and len(txt(r))>15 and 'et al.' not in txt(r)]; return rs[0].find(W+'rPr')
def build(p,plist,spec,anch={},drop=()):
    """p: alter Absatz, plist: neue Texte (1..n Absaetze), spec: Zitattext -> ('F',key,kw) / 'Y' ; fehlt er, wird ein vorhandenes Feld mit gleichem Text verwendet."""
    rpr=basepr(p); pool=[(fld(g),g) for k,g in segs(p) if k=='f']; ppr=p.find(W+'pPr')
    marks={}
    for x in list(p):
        i=x.get(W+'id') if x.tag in(W+'commentRangeStart',W+'commentRangeEnd') else None
        if x.tag==W+'r' and x.find(W+'commentReference') is not None: i=x.find(W+'commentReference').get(W+'id')
        if i: marks.setdefault(i,[]).append(x)
    known={i for v in anch.values() for i in v}; assert set(marks)==known,(set(marks),known)
    keep=[e.tag for e in p if e.tag not in(W+'pPr',W+'r',W+'proofErr',W+'commentRangeStart',W+'commentRangeEnd',W+'bookmarkStart',W+'bookmarkEnd')]; assert not keep,keep
    bms=[e for e in p if e.tag in(W+'bookmarkStart',W+'bookmarkEnd')]; assert not bms,[b.get(W+'name') for b in bms]
    out=[]
    keys=sorted(set(spec)|{d for d,_ in pool},key=len,reverse=True)
    for text in plist:
        q=etree.Element(W+'p')
        if ppr is not None: q.append(copy.deepcopy(ppr))
        def plain(s_):
            hit=next(((a,i) for a,i in anch.items() if a in s_),None)
            if not hit: return texts(s_,rpr)
            a,ids=hit; l,r_=s_.split(a,1); mk=[marks[i] for i in ids]
            st=[m for g in mk for m in g if m.tag==W+'commentRangeStart']; en=[m for g in mk for m in g if m.tag==W+'commentRangeEnd']; rf=[m for g in mk for m in g if m.tag==W+'r']
            anch.pop(a); return texts(l,rpr)+st+texts(a,rpr)+en+rf+plain(r_)
        for part in re.split('('+'|'.join(map(re.escape,keys))+')',text):
            if part in spec:
                s_=spec[part]
                if s_=='Y': es=texts(part,rpr,True)
                else: es=field(part,s_[1],rpr,**s_[2])
            elif part in keys:
                k=next(i for i,(d,_) in enumerate(pool) if d==part); es=pool.pop(k)[1]
            else: es=plain(part) if part else []
            for e in es: q.append(e)
        out.append(q)
    assert not anch,anch
    assert sorted(d for d,_ in pool)==sorted(drop),[d for d,_ in pool]; dropped.extend(d for d,_ in pool)
    left=[c for q in out for c in re.findall(r'\([^()]*\b(?:19|20)\d\d[a-z]?\b[^()]*\)',''.join(txt(r) for r in q.findall(W+'r') if r.find(W+'rPr/'+W+'highlight') is None))]
    for q in out:
        for k,g in segs(q):
            if k=='t':
                s_=''.join(txt(r) for r in g if r.find(W+'rPr/'+W+'highlight') is None); assert not re.search(r'\((?:[^()]*, )?(?:19|20)\d\d[a-z]?[,;)]',s_),s_
    at=p
    for q in out: at.addnext(q); at=q
    body.remove(p); return out
def edit(p,a,b): rep(p,a,b)
# 1.1 / 1.2
p=find('In special-purpose'); full=norm(M('In special-purpose',md1)); rp=basepr(p)
rep(p,'which can make suitable assemblies from earlier projects hard to find.','which can make suitable assemblies from earlier projects hard to find. The motivation in this paragraph follows Fastabend et al. @@, a paper from the same research collaboration.')
split_insert(p,'@@',field('(2027)','ICED',rp,sup=True)); assert txt(p).strip()==full,(txt(p),full)
p=find("An assembly's function is not an objective"); build(p,[norm(M("An assembly's function is not",md1))],{},{'Different':['14']})
# 2.1
pa=lambda s_,l:{s_:('F','Pahl',dict(loc=l))}
P16='(Pahl et al., 2021, p. 16)'
p=find('In engineering design, a technical'); o=build(p,[M2('Pahl et al. (2021, p. 14)').replace(P16,'(@@)',1).replace(P16,'(##)').replace('(@@)',P16)],{'(2021, p. 14)':('F','Pahl',dict(loc='14',sup=True)),'(##)':('F','Pahl',dict(loc='16'))},{'function, that is':['22']}) if 0 else None
def fixshow(q):
    pass
def build21():
    t=M2('Pahl et al. (2021, p. 14)'); i=t.index(P16)+len(P16); t=t[:i]+t[i:].replace(P16,'(Pahl et al., 2021, p.\u200b16)')
    q=build(p,[t],{'(2021, p. 14)':('F','Pahl',dict(loc='14',sup=True)),'(Pahl et al., 2021, p.\u200b16)':('F','Pahl',dict(loc='16'))},{'function, that is':['22']})[0]
    for x in q.iter(W+'t'): x.text=(x.text or '').replace('p.\u200b16','p. 16')
    for x in q.iter(W+'instrText'): x.text=(x.text or '').replace('p.\u200b16','p. 16').replace('\\u200b',' ')
    return q
q=build21()
o=find('Researchers have investigated automated')
A,B_,C_=M2('A typical function description'),M2('For handling technology, Dang'),M2('Previous studies have explored').replace('2026c','2026b')
res=build(o,[A,B_,C_],{'(Pahl et al., 2021, p. 15)':('F','Pahl',dict(loc='15')),'(Pahl et al., 2021, pp. 16–17)':('F','Pahl',dict(loc='16-17')),'(2000)':'Y','(2002)':'Y','(Hirtz et al., 2002)':'Y','(Stone and Wood, 2000)':'Y','(2015)':'Y','(2024)':('F','Hesse',dict(sup=True)),'(Han et al., 2019)':'Y','(2019)':'Y','(2022)':'Y'},{'Previous studies':['23']})
# 2.2
p=find('The technical documentation considered'); build(p,[M2('Technical product documentation comprises'),M2('Four types of documents are relevant')],{'(Vajna et al., 2018, pp. 288, 525, 636)':'Y'},{'Technical product documentation':['25']})
p=find('No single document necessarily'); build(p,[M2('The four document types described')],{'(Vajna et al., 2018, p. 58)':'Y','(Jeon et al., 2016)':'Y','(Shahwan et al., 2015, sec. 4.3)':('F','Shahwan',dict(loc='4.3',label='section')),'(Fastabend et al., 2026a; Section 3.2)':('F','Fa',dict(suffix='; Section 3.2'))},{'do not necessarily state':['26']},drop=['(2015, sec. 4.3)'])
# 2.3 / 2.4
p=find('LLMs are neural networks'); rep(p,'LLMs are neural networks','LLMs are machine learning models, more precisely neural networks')
p=find('A model can receive technical'); build(p,[M2('A model can receive technical')],{},{'The same documents':['28']})
p=find('A prompt is the input that'); t=txt(p); a=t[t.index(' The four prompt variants in this thesis differ'):]; rep(p,a,'')
# 2.5
p=find('Evaluating automated classification requires'); BS='(Beyer et al., 2020; Shankar et al., 2020)'
build(p,[M2('In classification, an item is'),M2('Items are often labeled'),M2('Reference labels can therefore')],{'(Artstein and Poesio, 2008, p. 557)':('F','Artstein',dict(loc='557')),'(Artstein and Poesio, 2008, pp. 556, 574)':('F','Artstein',dict(loc='556, 574'))},{'Disagreement':['32']})
p=bodyp_=[x for x in body if x.tag==W+'p' and "In this thesis, agreement is measured with" in txt(x)]; assert len(p)==1; rep(p[0],'In this thesis, agreement is measured with',"One such coefficient is")
p=find('where Dₒ denotes'); rep(p,'varies between items, as in this thesis (Section 4.4).','varies between items.')
tt=[x for x in p.iter(W+'t') if (x.text or '').startswith('. Krippendorff')and "'" not in x.text and '’' not in x.text]; assert len(tt)==1,[x.text for x in p.iter(W+'t')]; tt[0].text='. It is therefore used in this thesis (Section 4.4)'+tt[0].text
# 2.6
p=find('All of these metrics are'); build(p,[M2('All of these metrics are'),M2('An alternative is the bootstrap'),M2('To obtain an interval, samples')],{'(Demšar, 2006, pp. 6, 10)':'Y','(Demšar, 2006, pp. 7–8)':'Y','(Kruskal and Wallis, 1952)':'Y','(Dror et al., 2018, p. 1388)':'Y'},{'the bootstrap, which':['35']}) if 0 else None
def b26():
    t=M2('An alternative is the bootstrap').replace('(Efron and Tibshirani, 1993)','(Efron and Tibshirani,\u200b1993)')
    r=build(p,[M2('All of these metrics are'),t,M2('To obtain an interval, samples')],{'(Demšar, 2006, pp. 6, 10)':'Y','(Demšar, 2006, pp. 7–8)':'Y','(Kruskal and Wallis, 1952)':'Y','(Dror et al., 2018, p. 1388)':'Y','(Efron and Tibshirani,\u200b1993)':('F','Efron',{})},{'the bootstrap':['35']})
    for x in r[1].iter():
        if x.tag in(W+'t',W+'instrText'): x.text=(x.text or '').replace('\u200b',' ').replace('\\u200b',' ')
b26()
# 2.7
p=find('Section 2.1 described approaches'); build(p,[M2('Section 2.1 described approaches')],{'(2027)':('F','ICED',dict(sup=True))})
p=find('Vision-based methods use'); q=clone(p,'x'); r=q.find(W+'r'); rp=basepr(p); q.remove(r)
for part in re.split(r'(\(Doris et al\., 2025\))',M2('A further line of research')):
    for e in texts(part,rp,part.startswith('(Doris')): q.append(e)
p.addnext(q)
# 4.1.1 / 5.3
p=find('Following the concept of main'); tt=[x for x in p.iter(W+'t') if '. Apart from the gripper' in (x.text or '')]; assert len(tt)==1; tt[0].text=tt[0].text.replace('. Apart from the gripper','. The system boundary is the assembly as a whole. Actuators that only serve auxiliary functions, such as clamping or locking, do not affect the class. Apart from the gripper')
p=find('Because prompt design can'); rep(p,'and four worked examples.','and four worked examples. These examples follow the idea of few-shot prompting (Section 2.4), but are short textual descriptions rather than complete assemblies with their documentation.')
# 6.3: noch kein Zotero-Feld, Markierung war verloren gegangen
p=[x for x in body if x.tag==W+'p' and '(Huang et al., 2025)' in txt(x)]; assert len(p)==1; p=p[0]
r1=next(r for r in p.findall(W+'r') if txt(r).endswith('(Huang ')); r2=r1.getnext(); r3=r2.getnext(); assert txt(r2)=='et al.' and txt(r3).startswith(', 2025)')
rp=basepr(p); r1.find(W+'t').text=txt(r1)[:-7]; rest=txt(r3)[7:]
new_=texts('(Huang et al., 2025)',rp,True)+[run(rest,rp)]; p.remove(r2); p.remove(r3); at=r1
for e in new_: at.addnext(e); at=e
# ---- Antworten
W14='{http://schemas.microsoft.com/office/word/2010/wordml}';W15='{http://schemas.microsoft.com/office/word/2012/wordml}';CID='{http://schemas.microsoft.com/office/word/2016/wordml/cid}';CEX='{http://schemas.microsoft.com/office/word/2018/wordml/cex}'
cx={n:etree.fromstring(z.read(f'word/{n}.xml')) for n in('comments','commentsExtended','commentsIds','commentsExtensible')}
def ctext(c,s_): ts=list(c.iter(W+'t')); ts[0].text=s_; [setattr(t,'text','') for t in ts[1:]]
old=[c for c in cx['comments'] if txt(c)=='korrigiert: Grenzen der Koeffizienten bei Mehrdeutigkeit ergänzt']; assert len(old)==1; ctext(old[0],'Grenzen ergänzt')
nid=max(int(c.get(W+'id')) for c in cx['comments'])+1; nrep=0
KJ=open(T+'Kommentare_Jonas_28.12.md').read()
def ans(n): s_=KJ[KJ.index(f'\n## {n}. '):]; return re.search(r'\*\*回复\*\*：(.*)',s_)[1].strip()
for cid,n in {'10':3,'14':5,'21':7,'22':8,'23':9,'25':10,'26':11,'28':12,'32':14,'35':16,'39':19}.items():
    par=[c for c in cx['comments'] if c.get(W+'id')==cid][0]; assert 'Fastabend' in par.get(W+'author'); pid=[p.get(W14+'paraId') for p in par.iter(W+'p')][-1]
    tpl=old[0]; c=copy.deepcopy(tpl); npid='%08X'%random.randrange(0x10000000,0x7FFFFFF0); did='%08X'%random.randrange(0x10000000,0x7FFFFFF0)
    c.set(W+'id',str(nid)); c.set(W+'date','2026-12-29T20:30:00Z'); c.findall(W+'p')[0].set(W14+'paraId',npid); ctext(c,ans(n)); print(' ',cid,txt(par)[:50],'->',ans(n)); par.addnext(c)
    e=etree.SubElement(cx['commentsExtended'],W15+'commentEx'); e.set(W15+'paraId',npid); e.set(W15+'paraIdParent',pid); e.set(W15+'done','0')
    e=etree.SubElement(cx['commentsIds'],CID+'commentId'); e.set(CID+'paraId',npid); e.set(CID+'durableId',did)
    e=etree.SubElement(cx['commentsExtensible'],CEX+'commentExtensible'); e.set(CEX+'durableId',did); e.set(CEX+'dateUtc','2026-12-29T19:30:00Z')
    for tag in('commentRangeStart','commentRangeEnd'):
        m=[x for x in root.iter(W+tag) if x.get(W+'id')==cid][0]; y=copy.deepcopy(m); y.set(W+'id',str(nid)); m.addnext(y)
    rr=[r for r in root.iter(W+'r') if r.find(W+'commentReference') is not None and r.find(W+'commentReference').get(W+'id')==cid][0]; y=copy.deepcopy(rr); y.find(W+'commentReference').set(W+'id',str(nid)); rr.addnext(y)
    nid+=1; nrep+=1
for n,r_ in cx.items(): new[f'word/{n}.xml']=etree.tostring(r_,xml_declaration=True,encoding='UTF-8',standalone=True)
z1=allz(); lost=[x for x in z0 if x not in z1]; print('Zotero vorher',len(z0),'nachher',len(z1),'neu',nadd,'entfallen',dropped,len(lost)); assert len(z1)==len(z0)+nadd-len(dropped) and len(lost)==len(dropped)
c1=len(list(root.iter(W+'commentReference'))); print('Kommentare',com0,'->',c1); assert c1==com0+nrep
with zipfile.ZipFile(OUT,'w',zipfile.ZIP_DEFLATED) as o:
    for i in z.infolist():
        if i.is_dir(): continue
        d=etree.tostring(root,xml_declaration=True,encoding='UTF-8',standalone=True) if i.filename=='word/document.xml' else new.get(i.filename) or z.read(i.filename)
        o.writestr(i,d)
