"""Ergänzt die unkorrigierten p-Werte (Differenzen_Mensch_LLM_R3.xlsx, Fotos 25.12.) in Tab. E.5/E.6; prüft Holm."""
import sys,re,zipfile
sys.path.insert(0,'/home/claude/repoma/tools/word_build'); import build as B
from lxml import etree
M={'Gemini 2.5 Pro':[.0002,.0002,.0003],'Gemini 2.5 Flash':[.0003,.0002,.0649],'Claude Haiku 4.5':[.9278,.5134,.0111],'GPT-5.5':[.1113,.0256,.0507],'DeepSeek-V4-Flash':[.4221,.2371,.1023]}
L={'Pro − Flash':[.1937,.2169,.7518],'Pro − Haiku':[.0001,.0023,.0032],'Pro − GPT':[.0102,.1041,.0140],'Pro − DeepSeek':[.0003,.0069,.0406],'Flash − Haiku':[.0001,.0069,.0064],'Flash − GPT':[.0830,.4408,.0375],'Flash − DeepSeek':[.0037,.0357,.0628],'Haiku − GPT':[.1337,.1966,.5012],'Haiku − DeepSeek':[.2345,.5075,.1395],'GPT − DeepSeek':[.4563,.3414,.8578]}
def holm(ps):
    o=sorted(range(len(ps)),key=lambda i:ps[i]); r=[0]*len(ps); m=0
    for k,i in enumerate(o): m=max(m,min(1,(len(ps)-k)*ps[i])); r[i]=m
    return r
H=open('/home/claude/repoma/thesis/Ergebnisse_Differenzen_Holm_R3.md').read()
def cell(c):
    m=re.match(r'\s*(\S+ \[[^\]]*\]).*?\((?:p_Holm )?([\d.]+)\)',c); return m.group(1),m.group(2)
adj={}
for r in H.split('\n'):
    c=r.strip().strip('|').split('|')
    if r.startswith('| ') and '[' in r and c[0].strip() in {**M,**L}: adj[c[0].strip()]=[cell(x) for x in c[1:4]]
for D in (M,L):
    for t in range(3):
        for (k,v),h in zip(D.items(),holm([v[t] for v in D.values()])):
            a=float(adj[k][t][1]); assert abs(a-h)<=len(D)*0.00005+0.0001,(k,t,a,h)
print('Holm-Prüfung: alle',3*(len(M)+len(L)),'Werte passen')
if len(sys.argv)<3: sys.exit()
N={'Pro':'Gemini 2.5 Pro','Flash':'Gemini 2.5 Flash','Haiku':'Claude Haiku 4.5','GPT':'GPT-5.5','DeepSeek':'DeepSeek-V4-Flash'}
inp={'Claude Haiku 4.5':'PDF','Gemini 2.5 Flash':'PDF','Gemini 2.5 Pro':'PDF','GPT-5.5':'Image','DeepSeek-V4-Flash':'Text'}
st=lambda a:'\u00a0*' if float(a)<.05 else ''
t5='| Configuration | All: p | Adj. p | Unambiguous: p | Adj. p | Ambiguous: p | Adj. p |\n|---|---:|---:|---:|---:|---:|---:|\n'+'\n'.join(f'| {k} ({inp[k]}) − human | '+' | '.join(f'{M[k][t]:.4f} | {adj[k][t][1]}{st(adj[k][t][1])}' for t in range(3))+' |' for k in inp)
t6='| Comparison | All | p / adj. p | Unambiguous | p / adj. p | Ambiguous | p / adj. p |\n|---|---|---:|---|---:|---|---:|\n'+'\n'.join('| '+' − '.join(N[x] for x in k.split(' − '))+' | '+' | '.join(f'{adj[k][t][0]} | {L[k][t]:.4f} / {adj[k][t][1]}{st(adj[k][t][1])}' for t in range(3))+' |' for k in L)
z=zipfile.ZipFile(sys.argv[1]); root=etree.fromstring(z.read('word/document.xml')); W='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
NS=' '.join(f'xmlns:{k}="{v}"' for k,v in root.nsmap.items() if k)
txt=lambda e:''.join(t.text or '' for t in e.iter(W+'t')); f0=[i.text for i in root.iter(W+'instrText')]
for key,new in (('Claude Haiku 4.5 (PDF) − human0.9278',t5),('Gemini 2.5 Pro − GPT-5.5',t6)):
    c=[t for t in root.iter(W+'tbl') if key in txt(t)]; assert len(c)==1,(key,len(c))
    c[0].getparent().replace(c[0],list(etree.fromstring(f'<x {NS}>{B.table(new)}</x>'.encode()))[0])
for p in list(root.iter(W+'p')):
    if txt(p).startswith('[Unadjusted p-values to be added'): p.getparent().remove(p)
for t in root.iter(W+'t'):
    for a,b in ((': Adjusted p-values of the differences',': Unadjusted and adjusted p-values of the differences'),('(percentage points) and adjusted p-values (185','(percentage points) with unadjusted and adjusted p-values (185')):
        if a in (t.text or ''): t.text=t.text.replace(a,b)
assert f0==[i.text for i in root.iter(W+'instrText')]
with zipfile.ZipFile(sys.argv[2],'w',zipfile.ZIP_DEFLATED) as o:
    for it in z.infolist():
        if not it.is_dir(): o.writestr(it, etree.tostring(root,xml_declaration=True,encoding='UTF-8',standalone=True) if it.filename=='word/document.xml' else z.read(it.filename))
