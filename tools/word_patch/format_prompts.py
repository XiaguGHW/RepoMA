"""Anhang D: Prompts als einzeilige Kästen (Tabelle 1x1 je Prompt), Courier New, Wortlaut unverändert."""
import sys,re,zipfile
sys.path.insert(0,'/home/claude/repoma/tools/word_build'); import build as B
from lxml import etree
W='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
z=zipfile.ZipFile(sys.argv[1]); root=etree.fromstring(z.read('word/document.xml')); body=root.find(W+'body')
NS=' '.join(f'xmlns:{k}="{v}"' for k,v in root.nsmap.items() if k)
def lines(p):
    s=''
    for e in p.iter():
        if e.tag==W+'t': s+=e.text or ''
        elif e.tag==W+'br': s+='\n'
        elif e.tag==W+'tab' and e.getparent().tag==W+'r': s+='\t'
        elif e.tag==W+'noBreakHyphen': s+='-'
    return s.split('\n')
f0=[i.text for i in root.iter(W+'instrText')]
els=list(body); st=lambda e:e.tag==W+'p' and e.find(W+'pPr') is not None and e.find(W+'pPr').find(W+'pStyle') is not None and e.find(W+'pPr').find(W+'pStyle').get(W+'val')
H=[i for i,e in enumerate(els) if st(e)=='berschrift2']
iD=next(i for i in H if ''.join(lines(els[i])).startswith('Appendix D')); iE=next(i for i in H if ''.join(lines(els[i])).startswith('Appendix E'))
src=els[iD+1:iE]; assert all(e.tag==W+'p' for e in src) and not any(e.find('.//'+W+'sectPr') is not None for e in src)
L=[l for e in src for l in lines(e)]; P={}; cur=None
for l in L:
    m=re.match(r'^(P[1-4]):\s*(.*)$',l)
    if m: cur=m.group(1); P[cur]=[m.group(2)] if m.group(2) else []; continue
    if cur: P[cur].append(l)
    else: assert not l.strip()
assert list(P)==['P1','P2','P3','P4']
for v in P.values():
    while v and not v[0].strip(): v.pop(0)
    while v and not v[-1].strip(): v.pop()
def line(l):
    mono=re.match(r'^\s*[|+]',l); sz=14 if mono else 17
    m=re.match(r'^( *)(- |\* |-> |\d\. |\([a-c]\) |)',l); lead=len(m.group(1)); hang=lead+len(m.group(2)); cw=sz/2*0.6*20
    ind='' if mono or hang==0 else f'<w:ind w:left="{int(hang*cw)}" w:hanging="{int(hang*cw)}"/>'
    r=f'<w:rPr><w:rFonts w:ascii="Courier New" w:hAnsi="Courier New" w:cs="Courier New"/><w:noProof/><w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/><w:lang w:val="de-DE"/></w:rPr>'
    kn='<w:keepNext/>' if re.match(r'^(\s*\+|\s*\||###|=====)',l) else ''
    return f'<w:p><w:pPr>{kn}<w:suppressAutoHyphens/><w:spacing w:before="0" w:after="0" w:line="240" w:lineRule="auto"/>{ind}<w:jc w:val="left"/>{r}</w:pPr>'+(f'<w:r>{r}<w:t xml:space="preserve">{B.esc(l)}</w:t></w:r>' if l else '')+'</w:p>'
def box(ls):
    b=''.join(f'<w:{x} w:val="single" w:sz="4" w:space="0" w:color="7F7F7F"/>' for x in ('top','left','bottom','right'))
    return (f'<w:tbl><w:tblPr><w:tblW w:w="9354" w:type="dxa"/><w:tblBorders>{b}</w:tblBorders><w:tblLayout w:type="fixed"/><w:tblCellMar><w:top w:w="113" w:type="dxa"/><w:left w:w="140" w:type="dxa"/><w:bottom w:w="113" w:type="dxa"/><w:right w:w="140" w:type="dxa"/></w:tblCellMar></w:tblPr>'
     f'<w:tblGrid><w:gridCol w:w="9354"/></w:tblGrid><w:tr><w:tc><w:tcPr><w:tcW w:w="9354" w:type="dxa"/><w:shd w:val="clear" w:color="auto" w:fill="F7F7F7"/></w:tcPr>{"".join(map(line,ls))}</w:tc></w:tr></w:tbl>')
X=[B.para('The prompts are reproduced below in their original German wording.',jc='both')]
for n,(k,v) in enumerate(P.items(),1):
    X.append(f'<w:p><w:pPr><w:keepNext/><w:spacing w:before="240" w:after="120"/><w:rPr>{B.LANG}</w:rPr></w:pPr><w:r><w:rPr><w:b/>{B.LANG}</w:rPr><w:t>D.{n} Prompt {k}</w:t></w:r></w:p>'); X.append(box(v))
X.append('<w:p><w:pPr><w:spacing w:after="0" w:line="240" w:lineRule="auto"/></w:pPr></w:p>')
pos=els[iD]
for e in src: body.remove(e)
for f in list(etree.fromstring(f'<x {NS}>{"".join(X)}</x>'.encode())): pos.addnext(f); pos=f
# Prüfung: Wortlaut identisch
new=[l for t in body.iter(W+'tbl') if len(list(t.iter(W+'tc')))==1 and 'Du bist ein' in ''.join(lines(t)) for p in t.iter(W+'p') for l in lines(p)]
old=[l for v in P.values() for l in v]; assert new==old and [x for x in ''.join(L) if not x.isspace()]==[x for x in ''.join(f'{k}:'+''.join(v) for k,v in P.items()) if not x.isspace()]
assert f0==[i.text for i in root.iter(W+'instrText')]
print({k:len(v) for k,v in P.items()},'Wortlaut unverändert')
with zipfile.ZipFile(sys.argv[2],'w',zipfile.ZIP_DEFLATED) as o:
    for it in z.infolist():
        if not it.is_dir(): o.writestr(it, etree.tostring(root,xml_declaration=True,encoding='UTF-8',standalone=True) if it.filename=='word/document.xml' else z.read(it.filename))
