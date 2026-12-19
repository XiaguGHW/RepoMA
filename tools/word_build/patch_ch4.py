# Kap. 4 (bleibt aus der Word-Vorlage): kleine Textergänzungen aus chapter_4.md nachziehen
import re
W='/tmp/w29/new/word/document.xml'
d=open(W,encoding='utf-8').read()
key='resolved the disagreement only in E2.'
add=' In Chapter 5, regimes E1 and E2 are combined as unambiguous assemblies and regime M is referred to as ambiguous.'
if add.strip() not in d:
    i=d.index(key); j=d.index('</w:r>',i)+len('</w:r>')
    r0=d.rfind('<w:r>',0,i); r0b=d.rfind('<w:r ',0,i); r0=max(r0,r0b)
    rpr=re.search(r'<w:rPr>.*?</w:rPr>',d[r0:i],re.S)
    d=d[:j]+'<w:r>'+(rpr.group(0) if rpr else '')+'<w:t xml:space="preserve">'+add+'</w:t></w:r>'+d[j:]
    open(W,'w',encoding='utf-8').write(d); print('Kap. 4 ergänzt')
else: print('schon vorhanden')
