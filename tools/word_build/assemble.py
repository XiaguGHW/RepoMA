import re, sys, os, shutil, zipfile
sys.path.insert(0,'/tmp/w29'); import build as B
src='/tmp/w29/acc'; out='/tmp/w29/new'
shutil.rmtree(out,ignore_errors=True); shutil.copytree(src,out)
p=out+'/word/document.xml'; s=open(p,encoding='utf-8').read()
head=s[:s.index('<w:body>')+8]; body=s[s.index('<w:body>')+8:s.index('</w:body>')]
def toplevel(x):
    out=[];i=0;n=len(x)
    tagre=re.compile(r'<(/?)([\w:]+)[^>]*?(/?)>')
    while i<n:
        m=tagre.match(x,i); assert m, x[i:i+80]
        if m.group(3): out.append(m.group(0)); i=m.end(); continue
        name=m.group(2); depth=0; j=i
        for t in tagre.finditer(x,i):
            if t.group(2)!=name or t.group(3): continue
            depth+= -1 if t.group(1) else 1
            if depth==0: j=t.end(); break
        out.append(x[i:j]); i=j
    return out
els=toplevel(body)
assert ''.join(els)==body, (len(''.join(els)),len(body))
def text(x): return ''.join(re.findall(r'<w:t[^>]*>([^<]*)',x))
def h1(t): return next(i for i,e in enumerate(els) if 'w:val="berschrift1"' in e and text(e).strip()==t)
iI=h1('Introduction'); iC4=h1('Classification Framework and Ground-Truth Establishment')
iC5=h1('Experimental Evaluation'); iC6=h1('Evaluierung der Ergebnisse')
# keep sectPr paragraphs inside ranges (as empty paragraphs with their pPr)
def sect_keep(rng):
    k=[]
    for e in els[rng[0]:rng[1]]:
        if '<w:sectPr' in e and e.startswith('<w:p'):
            m=re.search(r'<w:pPr>.*?</w:pPr>',e,re.S); k.append('<w:p>'+m.group(0)+'</w:p>')
    return k
SUF='_alternating_sentences' if os.environ.get('FASSUNG')=='ueberarbeitet' else ''  # Kap. 1–3: Original oder Überarbeitung
print('Kapitel 1–3:',SUF or 'Original')
b13=sum((B.blocks(f'chapter_{n}{SUF}.md',f'# {n} ',None) for n in (1,2,3)),[])  # 23.12.: chapter_1-3.md aufgeteilt
b5=B.blocks('chapter_5_R3.md','The LLM-based classification is evaluated','## 待办')
b5=[('h1','Experimental Evaluation')]+b5+[('h2','Summary'),('p','[To be written.]')]
# chapters 1-3 with sectPr kept at end of chapter 1
new13=[]; chap=0; secs=sect_keep((iI,iC4))
for blk in b13:
    if blk[0]=='h1':
        chap+=1
        if chap==2 and secs: new13.append(secs.pop(0))
    new13+=B.render([blk],chap) if blk[0]!='h1' else B.render([blk],chap)
new13+=secs
# render needs chapter number for captions: rerender properly per chapter
def render_ch(bl,start):
    o=[];c=start-1
    for blk in bl:
        if blk[0]=='h1': c+=1
        o+=B.render([blk],c)
    return o
B.cnt={'Table':{},'Figure':{}}
B.IMGS.clear()
new13=[]; c=0; secs=sect_keep((iI,iC4)); pend=None
for blk in b13:
    if blk[0]=='h1':
        c+=1
        if c==2 and secs: new13.append(secs.pop(0))
    if blk[0]=='cap' and blk[1]=='Figure': pend=blk; 
    new13+=B.render([blk],c)
new13+=secs
new5=render_ch(b5,5)
def luft(o):
    for i in range(1,len(o)):
        if o[i-1].startswith('<w:tbl>') and o[i].startswith('<w:p><w:pPr><w:jc'): o[i]=o[i].replace('<w:pPr>','<w:pPr><w:spacing w:before="240"/>',1)
    return o
new13=luft(new13); new5=luft(new5)
# handle figure caption state across single-block calls: fix pending figure caption for 5.1
els2=els[:iI]+new13+els[iC4:iC5]+new5+els[iC6:]
body2=''.join(els2)
# ch4 edits
old4=re.search(r'<w:p[ >](?:(?!</w:p>).)*The technical information was retrieved from two systems\..*?</w:p>',body2,re.S)
md='\n'.join(open(f'/home/claude/repoma/thesis/chapter_{n}{SUF}.md',encoding='utf-8').read() for n in (1,2,3))
newtxt='The documentation of the assemblies was collected from Teamcenter and DFC (Section 3.2). Where documents were not available in DFC, technical drawings and bills of materials were generated directly from the engineering data in Teamcenter. For each assembly, the available material comprises the German and English designations, at least five CAD screenshots (one isometric view and four views taken from the corners of the assembly), technical drawings, bills of materials and data sheets.'  # Zwischentext; Absatz wird später in patch_ch4.py entfernt
seg=old4.group(0); ppr=re.search(r'<w:pPr>.*?</w:pPr>',seg,re.S)
body2=body2.replace(seg,'<w:p>'+(ppr.group(0) if ppr else '')+B.runs(newtxt)+'</w:p>')
body2=body2.replace('<w:t xml:space="preserve"> (Section 4.2)</w:t>','<w:t xml:space="preserve"> (Section 3.2)</w:t>',1)
s2=head+body2+'</w:body>'+s[s.index('</w:body>')+9:]
open(p,'w',encoding='utf-8').write(s2)
# images
rels=out+'/word/_rels/document.xml.rels'; r=open(rels,encoding='utf-8').read()
for rid,name,path in B.IMGS:
    shutil.copy(path,out+'/word/media/'+name)
    r=r.replace('</Relationships>',f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/{name}"/></Relationships>')
open(rels,'w',encoding='utf-8').write(r)
ct=out+'/[Content_Types].xml'; c=open(ct,encoding='utf-8').read()
if 'Extension="png"' not in c: c=c.replace('<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">','<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="png" ContentType="image/png"/>')
open(ct,'w',encoding='utf-8').write(c)
print('ok', len(B.IMGS), iI,iC4,iC5,iC6)
# Kapitelanfang auf neuer Seite (Hauptteil)
s3=open(p,encoding='utf-8').read()
H=['Introduction','State of the Art','Methodology','Classification Framework and Ground-Truth Establishment','Experimental Evaluation','Evaluierung der Ergebnisse','References']
def addpb(m):
    x=m.group(0); t=''.join(re.findall(r'<w:t[^>]*>([^<]*)',x)).strip()
    if t in H and 'pageBreakBefore' not in x:
        x=x.replace('<w:pStyle w:val="berschrift1"/>','<w:pStyle w:val="berschrift1"/><w:pageBreakBefore/>',1)
    return x
s3=re.sub(r'<w:p[ >](?:(?!</w:p>).)*?w:val="berschrift1"(?:(?!</w:p>).)*?</w:p>',addpb,s3)
open(p,'w',encoding='utf-8').write(s3)
print('pbb',s3.count('pageBreakBefore'))
# leere Überschrift 1 (trägt nur den Abschnittswechsel vor dem Verzeichnis) nicht nummerieren
s4=open(p,encoding='utf-8').read()
old='<w:pPr><w:pStyle w:val="berschrift1"/><w:sectPr'
assert s4.count(old)==1
s4=s4.replace(old,'<w:pPr><w:pStyle w:val="berschrift1"/><w:numPr><w:ilvl w:val="0"/><w:numId w:val="0"/></w:numPr><w:sectPr',1)
open(p,'w',encoding='utf-8').write(s4)
