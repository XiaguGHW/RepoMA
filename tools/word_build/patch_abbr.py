# 23.12.2026: Abkürzungsverzeichnis für r40; Kommentar 9 + Antwort 133 wandern von „TP“ zur Überschrift
import re
W='/tmp/w29/new/word/document.xml'
d=open(W,encoding='utf-8').read()
T=lambda x:''.join(re.findall(r'<w:t(?: [^>]*)?>([^<]*)</w:t>',x))
LISTE=[('AI','Artificial Intelligence'),('API','Application Programming Interface'),('BCa','Bias-Corrected and Accelerated'),
 ('BMG','Bosch Manufacturing Solutions'),('CAD','Computer-Aided Design'),('DFC','Documentation Tool for Customers'),
 ('IKTD','Institute for Engineering Design and Industrial Design'),('LLM','Large Language Model'),
 ('OCR','Optical Character Recognition'),('PDM','Product Data Management'),('PLM','Product Lifecycle Management')]
tb=[m for m in re.finditer(r'<w:tbl>.*?</w:tbl>',d,re.S) if 'True Positive' in T(m.group(0))]
assert len(tb)==1; tb=tb[0]; t=tb.group(0)
rows=re.findall(r'<w:tr[ >].*?</w:tr>',t,re.S)
vor=next(r for r in rows if T(r).startswith('CAD')); assert vor.count('<w:t>')==2, vor
def zeile(a,b):
    n=iter((a,b)); r=re.sub(r'<w:t>[^<]*</w:t>',lambda m:f'<w:t>{next(n)}</w:t>',vor)
    return re.sub(r' w14:(paraId|textId)="[^"]*"','',r)
neu=t[:t.index(rows[0])]+''.join(zeile(a,b) for a,b in LISTE)+t[t.rindex(rows[-1])+len(rows[-1]):]
d=d[:tb.start()]+neu+d[tb.end():]
# Überschrift = letzter Absatz „List of Abbreviations“ vor der Tabelle
h=[m for m in re.finditer(r'<w:p[ >](?:(?!</w:p>).)*</w:p>',d[:tb.start()],re.S) if T(m.group(0)).strip()=='List of Abbreviations'][-1]
p=h.group(0); k=p.index('</w:pPr>')+8 if '</w:pPr>' in p else p.index('>')+1
ref=lambda i:f'<w:r><w:rPr><w:rStyle w:val="Kommentarzeichen"/></w:rPr><w:commentReference w:id="{i}"/></w:r>'
q=p[:k]+'<w:commentRangeStart w:id="9"/><w:commentRangeStart w:id="133"/>'+p[k:-6]+'<w:commentRangeEnd w:id="9"/>'+ref(9)+'<w:commentRangeEnd w:id="133"/>'+ref(133)+'</w:p>'
d=d[:h.start()]+q+d[h.end():]
open(W,'w',encoding='utf-8').write(d); print('Abkürzungen:',len(LISTE))
