"""25.12.2026: überträgt die Änderungen seit r41 in das Word MIT Zotero-Zitaten (v0.4). Ersetzt nur geänderte Absätze; prüft, dass alle Zotero-Felder unverändert sind."""
import sys,re,copy,zipfile
sys.path.insert(0,'/home/claude/repoma/tools/word_build')
import build as B
from lxml import etree
T='/home/claude/repoma/thesis/'
SRC,OUT=sys.argv[1:3]
z=zipfile.ZipFile(SRC); raw=z.read('word/document.xml'); root=etree.fromstring(raw)
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main'; q=lambda t:f'{{{W}}}{t}'
NS=' '.join(f'xmlns:{k}="{v}"' for k,v in root.nsmap.items() if k)
def frag(x): return list(etree.fromstring(f'<x {NS}>{x}</x>'.encode()))
body=root.find(q('body'))
def txt(e): return ''.join(t.text or '' for t in e.iter(q('t')))
def zot(r):
    return [''.join(i.text or '' for i in r2.iter(q('instrText'))) for r2 in r.iter(q('r')) if r2.find(q('instrText')) is not None]
z0=[x for x in zot(root) if 'ZOTERO' in x or 'CSL' in x]; allinstr0=''.join(i.text or '' for i in root.iter(q('instrText')) )
P=[p for p in body.iter(q('p'))]
log=[]
def find(start):
    c=[p for p in P if txt(p).startswith(start) and not (p.find(q('pPr')) is not None and p.find(q('pPr')).find(q('pStyle')) is not None and 'verzeichnis' in p.find(q('pPr')).find(q('pStyle')).get(q('val')).lower())]
    assert len(c)==1,(start,len(c)); return c[0]
def rep(start,old,new):
    p=find(start); hit=[t for t in p.iter(q('t')) if old in (t.text or '')]
    assert len(hit)==1 and hit[0].text.count(old)==1,(start,old,len(hit))
    hit[0].text=hit[0].text.replace(old,new); hit[0].set('{http://www.w3.org/XML/1998/namespace}space','preserve'); log.append(start[:50])
md4=open(T+'chapter_4.md').read().split('\n'); md5=open(T+'chapter_5_R3.md').read().split('\n')
def mdl(md,start):
    c=[l for l in md if l.startswith(start)]; assert len(c)==1,(start,len(c)); return c[0]
def whole(start,md,mdstart=None):
    p=find(start); ts=[t for t in p.iter(q('t'))]
    assert not list(p.iter(q('fldChar'))) and not list(p.iter(q('commentReference'))),start
    new=mdl(md,mdstart or start); assert '**' not in new and '*' not in new.replace('* ','')
    ts[0].text=new; ts[0].set('{http://www.w3.org/XML/1998/namespace}space','preserve')
    for t in ts[1:]: t.text=''
    log.append(start[:50])
# Kap. 2/3: Kleinigkeiten an Zitaten (nur Text ausserhalb der Felder)
rep('The risk of 5 % applies','interval of the difference','interval of the difference ')
rep('According to Fastabend et al.','According to Fastabend et al.','According to Fastabend, Zheng, et al.')
# Kap. 4
rep('Classifications were recorded in an Excel','A timestamp was recorded automatically for each entry,','From the second session onwards, a timestamp was recorded automatically when a class was entered,')
rep('The workshop took place over four','independently classifying each assembly. ','independently classifying each assembly. Some of the engineers classified only a set of 32 assemblies on which the students had disagreed. ')
l=mdl(md4,'α was calculated for the assemblies'); i=l.index('The processing time of an assembly')
rep('α was calculated for the assemblies','The timestamps were used to determine processing times and calculate the mean time per assembly separately for engineers and students.',l[i:])
l=mdl(md4,'Valid annotation times'); a=l.index('The engineers required a mean '); b=l.index('These times include'); c=l.index('The median was lower')
rep('The engineers required a mean','These times include the research in Teamcenter and DFC that participants carried out where required.',l[c:])
rep('The engineers required a mean','The engineers required a mean ',l[:a]+'The engineers required a mean ')
# Kap. 5
for s in ['Six models from four providers','A separate request was submitted','Differences between two configurations','The gantry test was misapplied','Gemini 2.5 Pro reached the highest accuracy (Table 5.4','The processing time was recorded','Note: Token usage and cost']: whole(s,md5)
rep('According to the final reference, 105','(four assemblies).','(four assemblies); all combinations are listed in Appendix E.')
p=find('Of the 214 incorrect'); n=copy.deepcopy(find('Six models from four providers'))
nt=[t for t in n.iter(q('t'))]; nt[0].text=mdl(md5,'To examine how much the models gain')
for k in list(n.attrib): del n.attrib[k]
p.addnext(n); log.append('NEU 5.4: To examine how much')
tb=[t for t in body.iter(q('tbl')) if 'Time per assembly' in txt(t)]; assert len(tb)==1
want={r.split('|')[1].strip():[c.strip() for c in r.strip().strip('|').split('|')] for r in md5 if re.match(r'\| .*\| [\d,]+ \| [\d,]+ \| 0\.\d+ \|',r)}
for tr in list(tb[0].iter(q('tr')))[1:]:
    cs=list(tr.iter(q('tc'))); w=want[txt(cs[0]).replace('\xa0',' ').strip()]
    for c,v in zip(cs,w):
        if txt(c).replace('\xa0',' ').strip()!=v:
            t=list(c.iter(q('t'))); log.append(f'Tab. 5.6 {w[0]}: {txt(c)} -> {v}'); t[0].text=v; [setattr(x,'text','') for x in t[1:]]
# ---- Anhänge B, C, D, E
L=B.LANG; cnt={}
def head(t,pb=False):
    return f'<w:p><w:pPr><w:pStyle w:val="berschrift2"/>{"<w:pageBreakBefore/>" if pb else ""}<w:numPr><w:ilvl w:val="0"/><w:numId w:val="0"/></w:numPr><w:ind w:left="567" w:hanging="567"/></w:pPr><w:r><w:rPr>{L}</w:rPr><w:t>{B.esc(t)}</w:t></w:r></w:p>'
def sub(t): return f'<w:p><w:pPr><w:keepNext/><w:spacing w:before="240" w:after="120"/><w:rPr>{L}</w:rPr></w:pPr><w:r><w:rPr><w:b/>{L}</w:rPr><w:t>{B.esc(t)}</w:t></w:r></w:p>'
def cap(app,t,kind='Table'):
    k=(app,kind); cnt[k]=cnt.get(k,0)+1; n=cnt[k]; r=f'<w:rPr>{L}</w:rPr>'
    seq=('SEQ Tabelle' if kind=='Table' else 'SEQ Abbildung')+' \\* ARABIC'+(' \\r 1' if n==1 else '')
    kn='<w:keepNext/>' if kind=='Table' else ''
    return f'<w:p><w:pPr><w:pStyle w:val="Beschriftung"/>{kn}<w:jc w:val="both"/><w:rPr>{L}</w:rPr></w:pPr><w:r>{r}<w:t xml:space="preserve">{kind} {app}.</w:t></w:r>{B.fld(seq,n)}<w:r>{r}<w:t xml:space="preserve">: {B.esc(t)}</w:t></w:r></w:p>'
note=lambda t: B.render([('note',t)],0)[0]
txtp=lambda t,sp=False: B.para(t,jc='both',extra='<w:spacing w:before="240"/>' if sp else '')
def yellow(t): return f'<w:p><w:pPr><w:jc w:val="both"/></w:pPr><w:r><w:rPr><w:highlight w:val="yellow"/>{L}</w:rPr><w:t>{B.esc(t)}</w:t></w:r></w:p>'
X=[]
mdB=open(T+'appendix_B.md').read(); X.append(head('Appendix B: Experimental Setup',True))
aftertab=False
for blk in re.split(r'\n\s*\n',mdB):
    blk=blk.strip()
    if not blk or blk[:2] in ('# ','> '): continue
    if blk.startswith('## '): X.append(sub(blk[3:].split(' | ')[0])); aftertab=False; continue
    if blk.startswith('**Table'):
        (X.append('<w:p><w:pPr><w:spacing w:after="60" w:line="240" w:lineRule="auto"/></w:pPr></w:p>') if aftertab else None); aftertab=False; X.append(cap('B',re.match(r'\*\*Table B\.\d\. (.*?) / ',blk).group(1))); continue
    if blk.startswith('|'):
        rows=blk.split('\n'); rows[0]=re.sub(r' / [^|]*?(?= \|)','',rows[0]); X.append(B.table('\n'.join(rows))); aftertab=True; continue
    if blk.startswith('*Note'): X.append(note(blk.strip('*'))); aftertab=False; continue
    if B.CJK.search(blk): continue
    if blk.startswith('- '):
        for ln in blk.split('\n'): X.append(txtp(ln[2:]))
        continue
    X.append(txtp(blk,aftertab)); aftertab=False
m5='\n'.join(md5)+'\n\n'
X.append(head('Appendix C: Accuracy of Random Class Assignment'))
X.append(txtp(mdl(md5,'For a classifier that assigns one').replace('L_i','Lᵢ')))
mr=lambda t:f'<m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math"/></w:rPr><m:t xml:space="preserve">{t}</m:t></m:r>'
ss=lambda a,b:f'<m:sSub><m:e>{mr(a)}</m:e><m:sub>{mr(b)}</m:sub></m:sSub>'
fr=lambda a,b:f'<m:f><m:num>{a}</m:num><m:den>{b}</m:den></m:f>'
dl=lambda a,b,x:f'<m:d><m:dPr><m:begChr m:val="{a}"/><m:endChr m:val="{b}"/></m:dPr><m:e>{x}</m:e></m:d>'
X.append('<w:p><w:pPr><w:jc w:val="center"/></w:pPr><m:oMath>'+mr('E')+dl('[',']',ss('Acc','G'))+mr(' = ')+fr(mr('1'),dl('|','|',mr('G')))+
 f'<m:nary><m:naryPr><m:chr m:val="∑"/><m:limLoc m:val="undOvr"/><m:supHide m:val="1"/></m:naryPr><m:sub>{mr("i∈G")}</m:sub><m:sup/><m:e>'+fr(dl('|','|',ss('L','i')),dl('|','|',mr('C')))+'</m:e></m:nary></m:oMath></w:p>')
def tabs(title):
    i=m5.index(title); j=m5.index('\n| ',i)+1; k=m5.index('\n\n',j); return m5[j:k]
def addtab(app,md_title,nt=None):
    X.append(cap(app,re.sub(r'^Table \w\.\w: ','',md_title))); X.append(B.table(tabs(md_title)))
    X.append(note(nt) if nt else '<w:p><w:pPr><w:spacing w:after="120"/></w:pPr></w:p>')
addtab('C','Table C.1: Expected accuracy of random class assignment','Note: Of the 27 ambiguous assemblies, 26 have two allowed labels and one has three.')
X.append(head('Appendix D: Prompts')); X.append(yellow('[Prompts P1–P4 to be added]'))
X.append(head('Appendix E: Additional Results',True))
X.append(sub('E.1 Annotation Time (Section 4.5.3)')); X.append(yellow('[Insert the histogram Boxplot_Annotationszeit.png here]'))
X.append(cap('E','Distribution of the annotation time per assembly for engineers and students. Each bar shows the share of the classifications in the respective group that fall within an interval of 10 s.','Figure'))
X.append(sub('E.2 Allowed Labels of the Ambiguous Assemblies (Section 5.2)'))
mv=open(T+'Anhang_Verteilung_M.md').read(); i=mv.index('| Allowed labels'); X.append(cap('E','Combinations of allowed labels of the ambiguous assemblies (final reference, 27 of 185 assemblies)')); X.append(B.table(mv[i:mv.index('\n\n',i)]))
X.append(sub('E.3 Classification Based on the Designation Only (Section 5.4)'))
def nt(s): return mdl(md5,s)
addtab('E','Table E.x: Accuracy (%) with the designation only',nt('Note: With documentation: native input')) if False else None
def t_by(prefix,n=None):
    l=mdl(md5,prefix); X.append(cap('E',l.split(': ',1)[1])); X.append(B.table(tabs(l))); 
    if n: X.append(note(n))
    else: X.append('<w:p><w:pPr><w:spacing w:after="120"/></w:pPr></w:p>')
t_by('Table E.x: Accuracy (%) with the designation only',nt('Note: With documentation: native input'))
t_by('Table E.x: Mean accuracy (%) of the six models')
X.append(sub('E.4 Stability across the Ten Runs (Section 5.5)'))
t_by('Table E.x: Stability',nt('Note: Varying: assemblies'))
X.append(sub('E.5 Significance of the Differences (Section 5.6)'))
H=open(T+'Ergebnisse_Differenzen_Holm_R3.md').read()
N={'Pro':'Gemini 2.5 Pro','Flash':'Gemini 2.5 Flash','Haiku':'Claude Haiku 4.5','GPT':'GPT-5.5','DeepSeek':'DeepSeek-V4-Flash'}
def cell(c):
    m=re.match(r'\s*(\S+ \[[^\]]*\]).*?\((?:p_Holm )?([\d.]+)\)',c); return m.group(1),m.group(2)
S=lambda p:'*' if float(p)<0.05 else ''
rowsH=[r.strip().strip('|').split('|') for r in H.split('\n') if r.startswith('| ') and 'p_Holm' not in r.split('|')[1] and '[' in r]
hum={r[0].strip():[cell(c) for c in r[1:4]] for r in rowsH if '−' not in r[0]}; pair=[(r[0].strip(),[cell(c) for c in r[1:4]]) for r in rowsH if '−' in r[0]]
assert len(hum)==5 and len(pair)==10
X.append(cap('E','Adjusted p-values of the differences between the configurations and the human annotators (differences in Table 5.5)'))
inp={'Claude Haiku 4.5':'PDF','Gemini 2.5 Flash':'PDF','Gemini 2.5 Pro':'PDF','GPT-5.5':'Image','DeepSeek-V4-Flash':'Text'}
X.append(B.table('| Configuration | All | Unambiguous | Ambiguous |\n| --- | ---: | ---: | ---: |\n'+'\n'.join(f'| {k} ({inp[k]}) − human | '+' | '.join(p+('\u00a0*' if S(p) else '') for _,p in hum[k])+' |' for k in inp)))
X.append(note('Note: * significant after Holm correction over the five comparisons in each column (adjusted p < 0.05).'))
X.append(yellow('[Unadjusted p-values to be added from Differenzen_Mensch_LLM_R3.xlsx]'))
X.append(cap('E','Pairwise differences in accuracy between the configurations (percentage points) and adjusted p-values (185 assemblies)'))
X.append(B.table('| Comparison | All | Adj. p | Unambiguous | Adj. p | Ambiguous | Adj. p |\n| --- | --- | ---: | --- | ---: | --- | ---: |\n'+'\n'.join('| '+' − '.join(N[x] for x in k.split(' − '))+' | '+' | '.join(f'{d} | {p}'+('\u00a0*' if S(p) else '') for d,p in v)+' |' for k,v in pair)))
X.append(note('Note: Mean accuracy over ten runs with prompt P3 and native input; 95 % BCa intervals of the differences in brackets. * significant after Holm correction over the ten comparisons for each group of assemblies (adjusted p < 0.05).'))
X.append(sub('E.6 Duration of the Runs (Section 5.8)'))
t_by('Table E.x: Duration of the runs',nt('Note: Mean per assembly: mean duration'))
last=[c for c in body if c.tag==q('p') and txt(c).startswith('Klasse und Konfidenz eintragen; Zweitwahl')]; assert len(last)==1
e=last[0].getnext(); rm=0   # leere Füllabsätze bis zum Abschnittswechsel entfernen
while e is not None and e.find('.//'+q('sectPr')) is None:
    assert not txt(e).strip(); nx=e.getnext(); body.remove(e); e=nx; rm+=1
pos=last[0]
for f in frag(''.join(X)): pos.addnext(f); pos=f
# ---- Prüfung Zotero
z1=[x for x in zot(root) if 'ZOTERO' in x or 'CSL' in x]
assert z0==z1,'Zotero-Felder verändert!'
print('Zotero-Felder identisch:',sum('ZOTERO_ITEM' in x for x in z1),'ITEM,',sum('ZOTERO_BIBL' in x for x in z1),'BIBL'); print('entfernte Leerabsätze',rm); print('\n'.join(log))
etree.cleanup_namespaces(root,keep_ns_prefixes=list(k for k in root.nsmap if k))
new=etree.tostring(root,xml_declaration=True,encoding='UTF-8',standalone=True)
# ---- Kommentarantworten
c=z.read('word/comments.xml').decode()
def crep(cid,new_t):
    global c
    m=re.search(rf'<w:comment [^>]*w:id="{cid}".*?</w:comment>',c,re.S); o=m.group(0); ts=re.findall(r'<w:t[^>]*>[^<]*</w:t>',o)
    assert ts and 'Wird im Anhang' in ''.join(ts); n=o
    n=n.replace(ts[0],f'<w:t xml:space="preserve">{new_t}</w:t>',1)
    for t in ts[1:]: n=n.replace(t,'<w:t></w:t>',1)
    c=c.replace(o,n)
crep(82,'korrigiert: Kombinationen der zulässigen Labels aller mehrdeutigen Baugruppen (finale Referenz) in Tabelle E.1 im Anhang ergänzt.')
crep(88,'korrigiert: Median ergänzt (18 s / 21 s) und Verteilung der Annotationszeiten als Histogramm in Anhang E dargestellt.')
with zipfile.ZipFile(OUT,'w',zipfile.ZIP_DEFLATED) as o:
    for it in z.infolist():
        if it.is_dir(): continue
        o.writestr(it, new if it.filename=='word/document.xml' else c.encode() if it.filename=='word/comments.xml' else z.read(it.filename))
