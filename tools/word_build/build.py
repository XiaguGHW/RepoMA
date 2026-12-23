import re, json, html, shutil, os, struct
from PIL import Image
R='/home/claude/repoma/thesis/'
CJK=re.compile(r'[\u3000-\u303f\u4e00-\u9fff\uff00-\uffef]')
EQS=json.load(open('/home/claude/repoma/tools/word_build/eqs.json'))  # 23.12.: Formelnummern in Textreihenfolge
EQMAP={'(2.1)':4,'(2.2)':0,'(2.3a)':1,'(2.4)':3}

def blocks(fn, start, end):
    s=open(R+fn,encoding='utf-8').read()
    s=s[s.index(start):(s.index(end) if end else len(s))]
    out=[]; skip=False
    for blk in re.split(r'\n\s*\n',s):
        lines=[]
        for ln in blk.split('\n'):
            ln=ln.rstrip()
            if ln.startswith(('*[','**Table','**Figure','Table ')) and CJK.search(ln):
                ln=re.split(r'[（(][^）)]*[\u4e00-\u9fff]',ln)[0].rstrip()
                if CJK.search(ln): ln=re.sub(r'[\u3000-\u303f\u4e00-\u9fff\uff00-\uffef].*','',ln).rstrip()
            if CJK.search(ln) and not ln.startswith('#'): continue
            lines.append(ln)
        t='\n'.join(lines).strip()
        if not t: continue
        if t.startswith('### 与') or t.startswith('### 处理') and False: pass
        if re.match(r'### (与|处理)',t) or t.startswith('## 待') or t.startswith('# 待'):
            if t.startswith('### 与'): skip=True; continue
            if t.startswith('### 处理'): continue
        if t.startswith('## ') or t.startswith('# '): skip=False
        if skip: continue
        if t.startswith('### '):
            rest=t.split('\n',1)
            if len(rest)==2: out.append(('p',rest[1].strip()))
            continue
        if t=='---': continue
        if t.startswith('<img'): continue   # nur Vorschau im md
        if t.startswith('# '):
            out.append(('h1',re.sub(r'^# \d+ ','',t.split('\n')[0]).split('（')[0].strip())); continue
        if t.startswith('## '):
            h=re.sub(r'^## [\d.]+ ','',t.split('\n')[0]).split(' | ')[0].strip()
            out.append(('h2',h)); continue
        if t.startswith('|'): out.append(('table',t)); continue
        m=re.match(r'^\*{0,2}(Table|Figure) [\dA-Z]+\.\d+:\s*(.*?)\*{0,2}$',t)
        if m and '\n' not in t: out.append(('cap',m.group(1),m.group(2).strip('*'))); continue
        m=re.match(r'^\*\[(?:Figure [\d.]+: [^\]]*|thesis/figures/([^\]（\s]+))',t)
        if t.startswith('*['): out.append(('fig',t)); continue
        if t.startswith(">") or (t.startswith("- ") and not t.startswith("- **RQ")): continue
        if t.startswith("- **RQ"):
            for ln in t.split('\n'): out.append(('rq',ln[2:]))
            continue
        if re.search(r'\((2\.\d[ab]?)\)\s*$',t.split('\n')[0]):
            num=re.search(r'\((2\.\d[ab]?)\)',t).group(0)
            if num in EQMAP:
                out.append(('eq',EQMAP[num]))
                if num=='(2.3a)': out.append(('eq',2))
            continue
        if t.startswith('Note:') or t.startswith('Note '): out.append(('note',t)); continue
        out.append(('p',' '.join(x.strip() for x in t.split('\n'))))
    return out

LANG='<w:lang w:val="en-US"/>'
def esc(x): return html.escape(x,quote=False)
def runs(text, base='', size=None):
    parts=re.split(r'(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`|\[citation\])',text)
    o=''
    for p in parts:
        if not p: continue
        rp=base
        if p.startswith('**'): p=p[2:-2]; rp+='<w:b/>'
        elif p.startswith('*'): p=p[1:-1]; rp+='<w:i/>'
        elif p.startswith('`'): p=p[1:-1]
        if size: rp+=f'<w:sz w:val="{size}"/>'
        if p=='[citation]': rp+='<w:highlight w:val="yellow"/>'  # offene Quelle gelb markieren
        o+=f'<w:r><w:rPr>{rp}{LANG}</w:rPr><w:t xml:space="preserve">{esc(p)}</w:t></w:r>'
    return o
def para(text, style=None, jc=None, extra=''):
    ppr=''
    if style: ppr+=f'<w:pStyle w:val="{style}"/>'
    ppr+=extra
    if jc: ppr+=f'<w:jc w:val="{jc}"/>'
    return f'<w:p><w:pPr>{ppr}<w:rPr>{LANG}</w:rPr></w:pPr>{runs(text)}</w:p>'
def fld(instr, val):
    r=f'<w:rPr>{LANG}</w:rPr>'
    return (f'<w:r>{r}<w:fldChar w:fldCharType="begin"/></w:r><w:r>{r}<w:instrText xml:space="preserve"> {instr} </w:instrText></w:r>'
            f'<w:r>{r}<w:fldChar w:fldCharType="separate"/></w:r><w:r><w:rPr><w:noProof/>{LANG}</w:rPr><w:t>{val}</w:t></w:r><w:r>{r}<w:fldChar w:fldCharType="end"/></w:r>')
cnt={'Table':{},'Figure':{}}
def caption(kind, text, chap):
    seq='SEQ Tabelle' if kind=='Table' else 'SEQ Abbildung'
    cnt[kind][chap]=cnt[kind].get(chap,0)+1
    n=cnt[kind][chap]
    r=f'<w:rPr>{LANG}</w:rPr>'
    return (f'<w:p><w:pPr><w:pStyle w:val="Beschriftung"/>{"<w:keepNext/>" if kind=="Table" else ""}<w:jc w:val="both"/><w:rPr>{LANG}</w:rPr></w:pPr>'
            f'<w:r>{r}<w:t xml:space="preserve">{kind} </w:t></w:r>{fld("STYLEREF 1 \\s",chap)}<w:r>{r}<w:t>.</w:t></w:r>'
            f'{fld(seq+" \\* ARABIC \\s 1",n)}<w:r>{r}<w:t xml:space="preserve">: {esc(text)}</w:t></w:r></w:p>')

def table(md):
    rows=[r.strip().strip('|').split('|') for r in md.split('\n') if r.strip()]
    align=[ 'right' if c.strip().endswith(':') else 'left' for c in rows[1]]
    rows=[ [c.strip() for c in r] for i,r in enumerate(rows) if i!=1]
    # 19.12.: '89.1 ± 0.5' und '[84.4; 93.1]' nicht umbrechen (geschützte Leerzeichen)
    NB='\u00a0'
    def keep(c):
        c=c.replace(' ± ',NB+'±'+NB)
        return re.sub(r'\[([^\]]*?); ([^\]]*?)\]',lambda m:'['+m.group(1)+';'+NB+m.group(2)+']',c)
    rows=[[keep(c) for c in r] for r in rows]
    nc=len(rows[0])
    def lw(t): return max([len(w) for w in re.sub(r'\*','',t).split(' ')]+[1])
    lw_=[max([lw(rows[0][j])*1.2]+[lw(r[j]) for r in rows[1:] if j<len(r)]) for j in range(nc)]
    ml=[max(len(re.sub(r'\*','',r[j])) for r in rows if j<len(r)) for j in range(nc)]
    W=9360
    fs=16 if nc>=9 else (18 if nc>=7 else 20)
    cw={16:100,18:112,20:125}[fs]
    mw=[int(min(lw_[j],18)*cw)+240 for j in range(nc)]
    if sum(mw)>W: mw=[int(m*W/sum(mw)) for m in mw]
    extra=[max(min(ml[j],40)-lw_[j],0) for j in range(nc)]
    rest=W-sum(mw)
    ws=[mw[j]+(int(rest*extra[j]/sum(extra)) if sum(extra) else rest//nc) for j in range(nc)]; ws[-1]+=W-sum(ws)
    b='<w:tblBorders>'+''.join(f'<w:{x} w:val="single" w:sz="4" w:space="0" w:color="000000"/>' for x in ['top','left','bottom','right','insideH','insideV'])+'</w:tblBorders>'
    o=(f'<w:tbl><w:tblPr><w:tblStyle w:val="Tabellenraster"/><w:tblW w:w="{W}" w:type="dxa"/>{b}<w:tblLayout w:type="fixed"/>'
       '<w:tblCellMar><w:top w:w="60" w:type="dxa"/><w:left w:w="100" w:type="dxa"/><w:bottom w:w="60" w:type="dxa"/><w:right w:w="100" w:type="dxa"/></w:tblCellMar>'
       '<w:tblLook w:val="04A0" w:firstRow="1" w:lastRow="0" w:firstColumn="1" w:lastColumn="0" w:noHBand="0" w:noVBand="1"/></w:tblPr><w:tblGrid>'
       +''.join(f'<w:gridCol w:w="{w}"/>' for w in ws)+'</w:tblGrid>')
    for i,r in enumerate(rows):
        o+='<w:tr>'+('<w:trPr><w:tblHeader/></w:trPr>' if i==0 else '')
        for j in range(nc):
            c=r[j] if j<len(r) else ''
            shd='<w:shd w:val="clear" w:color="auto" w:fill="E7E6E6"/>' if i==0 else ''
            jc='left' if i==0 or j==0 else align[j]
            base='<w:rFonts w:cs="Arial"/>'+('<w:b/>' if i==0 else '')+'<w:color w:val="000000"/>'
            o+=(f'<w:tc><w:tcPr><w:tcW w:w="{ws[j]}" w:type="dxa"/>{shd}</w:tcPr><w:p><w:pPr>{"<w:keepNext/>" if i<len(rows)-1 else ""}<w:suppressAutoHyphens/><w:spacing w:after="40"/>'
                f'<w:jc w:val="{jc}"/><w:rPr><w:rFonts w:cs="Arial"/>{LANG}</w:rPr></w:pPr>{runs(c,base,fs) if c else ""}</w:p></w:tc>')
        o+='</w:tr>'
    return o+'</w:tbl>'

IMGS=[]
def image(path, cx_cm=16.0):
    im=Image.open(path); w,h=im.size
    cx=int(cx_cm*360000); cy=int(cx*h/w)
    rid=f'rIdNew{len(IMGS)+1}'; name=f'new_image{len(IMGS)+1}.png'
    IMGS.append((rid,name,path)); n=900+len(IMGS)
    return (f'<w:p><w:pPr><w:keepNext/><w:jc w:val="center"/><w:rPr>{LANG}</w:rPr></w:pPr><w:r><w:rPr>{LANG}</w:rPr><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0">'
            f'<wp:extent cx="{cx}" cy="{cy}"/><wp:docPr id="{n}" name="Picture {n}"/><wp:cNvGraphicFramePr><a:graphicFrameLocks xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" noChangeAspect="1"/></wp:cNvGraphicFramePr>'
            f'<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
            f'<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:nvPicPr><pic:cNvPr id="{n}" name="{name}"/><pic:cNvPicPr/></pic:nvPicPr>'
            f'<pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill><pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
            f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>')

# 19.12.: einheitlicher Stil, alle Abbildungen 16 cm
FIGS={'Figure 1.1':R+'figures/fig_1_1_structure.png','Figure 3.1':R+'figures/fig_3_1_research_approach_v2.png',
      'Figure 5.1':R+'figures/fig_5_1_reference_development.png','Figure 5.2':R+'figures/fig_5_2_accuracy_ci.png',
      'Figure 5.3':R+'figures/fig_5_3_konfusion_r3_16cm.png','Figure 5.4':R+'figures/fig_5_4_error_causes.png',
      'Figure 5.5':R+'figures/fig_5_5_cost_accuracy.png'}
PEND=[None]
def render(bl, chap0):
    o=[]; chap=chap0
    for b in bl:
        k=b[0]
        if k=='h1':
            o.append(f'<w:p><w:pPr><w:pStyle w:val="berschrift1"/></w:pPr><w:r><w:t>{esc(b[1])}</w:t></w:r></w:p>')
        elif k=='h2': o.append(f'<w:p><w:pPr><w:pStyle w:val="berschrift2"/></w:pPr><w:r><w:t>{esc(b[1])}</w:t></w:r></w:p>')
        elif k=='p': o.append(para(b[1],jc='both'))
        elif k=='rq': o.append(para(b[1],jc='both',extra='<w:ind w:left="567" w:hanging="567"/>'))
        elif k=='note': o.append(para(b[1],jc='both',extra='<w:spacing w:before="60" w:after="240"/>').replace('<w:rPr>'+LANG,'<w:rPr><w:sz w:val="18"/>'+LANG))
        elif k=='table': o.append(table(b[1]))
        elif k=='eq': o.append(EQS[b[1]].replace('<w:pStyle w:val="FirstParagraph" />',''))
        elif k=='cap':
            if b[1]=='Figure': PEND[0]=b[2]
            else: o.append(caption('Table',b[2],chap))
        elif k=='fig':
            m=re.match(r'^\*\[(Figure \d+\.\d+): (.*?)\]\*?$',b[1].strip())
            if m:   # Platzhalter mit eigener Beschriftung
                o.append(image(FIGS[m.group(1)],16.5)); o.append(caption('Figure',m.group(2).strip(),chap))
            else:   # Pfad-Platzhalter nach **Figure x.y: ...** (Beschriftung aus PEND)
                num=re.search(r'fig_(\d+)_(\d+)_',b[1]); key=f'Figure {num.group(1)}.{num.group(2)}'
                o.append(image(FIGS[key],16.5)); o.append(caption('Figure',PEND[0],chap)); PEND[0]=None
    return o
