"""Tab. E.6 neu: 'More accurate / Less accurate' statt A − B. Liest die alte Tabelle aus SRC, schreibt kleine Word-Datei OUT und md nach stdout."""
import sys,re,copy
from docx import Document
from docx.oxml.ns import qn
from docx.oxml import OxmlElement as O
SRC,OUT=sys.argv[1:3]; d=Document(SRC); body=d.element.body
T=lambda e:''.join(t.text or '' for t in e.iter(qn('w:t')))
old=[t for t in body.iter(qn('w:tbl')) if T(t).startswith('Comparison') and 'adj. p' in T(t)][0]
note=old.getnext(); rows=[[T(c) for c in r.findall(qn('w:tc'))] for r in old.findall(qn('w:tr'))][1:]
assert len(rows)==10
num=lambda s:float(s.replace('−','-').replace('+',''))
fmt=lambda v:f'{abs(v):.1f}' if v>=0 or abs(v)<.05 else f'−{abs(v):.1f}'
blocks=[]
for k,title in enumerate(['All assemblies (n = 185)','Unambiguous assemblies (n = 158)','Ambiguous assemblies (n = 27)']):
    L=[]
    for r in rows:
        a,b=r[0].split(' − '); m=re.fullmatch(r'(\S+) \[(\S+);\s(\S+)\]',r[1+2*k]); v,l,u=map(num,m.groups())
        p,q=re.fullmatch(r'(\S+) / (\d\.\d+)(?:\s\*)?',r[2+2*k]).groups(); sig=r[2+2*k].endswith('*'); assert sig==(float(q)<.05)
        if v<0: a,b,v,l,u=b,a,-v,-u,-l
        L.append((a,b,fmt(v),f'{fmt(l)} to {fmt(u)}',p,q,'yes' if sig else 'no',v))
    L.sort(key=lambda x:(-x[7],float(x[5]))); blocks.append((title,[x[:7] for x in L]))
head=['More accurate','Less accurate','Difference','95 % interval','p','Adj. p','Significant']
wd=[1850,1850,1220,1460,860,860,1260]
tr=old.findall(qn('w:tr')); hc,bc=tr[0].find(qn('w:tc')),tr[1].find(qn('w:tc'))
def cell(src,w,t,al,bold=False,span=None):
    c=copy.deepcopy(src); c.find(qn('w:tcPr')).find(qn('w:tcW')).set(qn('w:w'),str(w))
    if span: g=O('w:gridSpan'); g.set(qn('w:val'),str(span)); c.find(qn('w:tcPr')).find(qn('w:tcW')).addnext(g)
    c.find('.//'+qn('w:jc')).set(qn('w:val'),al); c.find('.//'+qn('w:t')).text=t
    sp=c.find('.//'+qn('w:spacing')); [sp.set(qn('w:'+k),v) for k,v in(('before','0'),('after','0'),('line','240'),('lineRule','auto'))]
    if bold: r=c.find('.//'+qn('w:r')).find(qn('w:rPr')); r.find(qn('w:rFonts')).addnext(O('w:b'))
    return c
AL=['left','left','right','right','right','right','center']
new=copy.deepcopy(old)
for r in new.findall(qn('w:tr')): new.remove(r)
for g,w in zip(new.find(qn('w:tblGrid')),wd): g.set(qn('w:w'),str(w))
def row(cells,header=False):
    r=O('w:tr'); p=O('w:trPr'); p.append(O('w:cantSplit'))
    if header: p.append(O('w:tblHeader'))
    r.append(p); [r.append(c) for c in cells]; new.append(r); return r
row([cell(hc,w,t,a) for w,t,a in zip(wd,head,AL)],True)
for title,L in blocks:
    r=row([cell(bc,sum(wd),title,'left',True,7)]); s=O('w:shd'); [s.set(qn('w:'+k),v) for k,v in(('val','clear'),('color','auto'),('fill','F2F2F2'))]
    r.find(qn('w:tc')).find(qn('w:tcPr')).append(s)
    for x in L: row([cell(bc,w,t,a,t=='yes') for w,t,a in zip(wd,x,AL)])
    for kn in list(new[-1].iter(qn('w:keepNext'))): kn.getparent().remove(kn)
N='Note: Difference in percentage points between the mean accuracies over ten runs with prompt P3 and native input; 95 % BCa interval of the difference. An interval that includes zero means that the other configuration could also be more accurate. Significant: adjusted p < 0.05 after Holm correction over the ten comparisons within each group of assemblies.'
note=copy.deepcopy(note); note.find('.//'+qn('w:t')).text=N
sect=body.findall(qn('w:sectPr'))[-1]
for e in list(sect):
    if e.tag in(qn('w:headerReference'),qn('w:footerReference')): sect.remove(e)
for e in list(body):
    if e is not sect: body.remove(e)
sect.addprevious(new); sect.addprevious(note)
for i,r in list(d.part.rels.items()):
    if r.reltype.split('/')[-1] not in('styles','settings','fontTable','theme','numbering','webSettings'): del d.part.rels[i]
for t in('w:footnotePr','w:endnotePr'):  # sonst meldet Word Reparaturen (Teile fehlen)
    for e in list(d.settings.element.iter(qn(t))): e.getparent().remove(e)
d.save(OUT)
print('| '+' | '.join(head)+' |\n|'+' --- |'*7)
for t,L in blocks: print(f'| **{t}** |  |  |  |  |  |  |'); [print('| '+' | '.join(x)+' |') for x in L]
print('\n'+N)
