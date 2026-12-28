"""Gemeinsamer Stil der Schemabilder (nach den Abbildungen im ICED-Paper): bearbeitbare PPTX + PNG (400 dpi)."""
import subprocess,os,glob
from pptx import Presentation
from pptx.util import Cm,Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE,MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN,MSO_ANCHOR
from pptx.oxml.ns import qn
from lxml import etree
BLUE,DARK,BAND,LINE,WHITE,BLACK,ORANGE='00519E','3E444C','EDEDED','787271','FFFFFF','000000','F4A26B'
class Fig:
    def __init__(s,w,h):
        s.p=Presentation(); s.p.slide_width=Cm(w); s.p.slide_height=Cm(h); s.s=s.p.slides.add_slide(s.p.slide_layouts[6])
    def box(s,x,y,w,h,lines,fill=DARK,color=WHITE,size=12,align='c',pad=.15,name=None):
        """lines: Liste (Text, fett) oder String"""
        b=s.s.shapes.add_shape(MSO_SHAPE.RECTANGLE,Cm(x),Cm(y),Cm(w),Cm(h)); st=b._element.find(qn('p:style')); st is not None and b._element.remove(st)
        if fill: b.fill.solid(); b.fill.fore_color.rgb=RGBColor.from_string(fill)
        else: b.fill.background()
        b.line.fill.background(); f=b.text_frame; f.word_wrap=True; f.vertical_anchor=MSO_ANCHOR.MIDDLE
        f.margin_left=f.margin_right=Cm(pad); f.margin_top=f.margin_bottom=Cm(.05)
        if isinstance(lines,str): lines=[(lines,False)]
        for i,(t,bold) in enumerate(lines):
            p=f.paragraphs[0] if i==0 else f.add_paragraph(); p.alignment={'c':PP_ALIGN.CENTER,'l':PP_ALIGN.LEFT}[align]
            r=p.add_run(); r.text=t; r.font.size=Pt(size); r.font.bold=bold; r.font.name='Arial'; r.font.color.rgb=RGBColor.from_string(color)
        if name: b.name=name
        return b
    def path(s,*pts):
        for i in range(len(pts)-1): s.line(*pts[i],*pts[i+1],head=i==len(pts)-2)
    def text(s,x,y,w,h,t,bold=False,size=12,align='l',color=BLACK): return s.box(x,y,w,h,[(l,bold) for l in t.split('\n')],fill=None,color=color,size=size,align=align,pad=0)
    def tb(s,x,y,w,h,title,sub='',fill=DARK,color=WHITE,size=12,sub_size=11,align='c',pad=.12):
        b=s.box(x,y,w,h,[(l,True) for l in title.split('\n')]+[(l,False) for l in sub.split('\n') if l],fill=fill,color=color,size=size,align=align,pad=pad)
        n=len(title.split('\n'))
        for p in b.text_frame.paragraphs[n:]:
            for r in p.runs: r.font.size=Pt(sub_size)
        return b
    def diamond(s,cx,cy,w,h,t,fill=BAND,color=BLACK,size=11):
        s.box(cx-w/2,cy-h/2,w,h,t)._element; b=s.s.shapes[-1]; b.auto_shape_type; b._element.spPr.find(qn('a:prstGeom')).set('prst','diamond')
        b.fill.fore_color.rgb=RGBColor.from_string(fill); b.text_frame.clear(); b.text_frame.margin_left=b.text_frame.margin_right=0; b.text_frame.word_wrap=False
        for i,l in enumerate(t.split('\n')):
            p=b.text_frame.paragraphs[0] if i==0 else b.text_frame.add_paragraph(); p.alignment=PP_ALIGN.CENTER; r=p.add_run(); r.text=l; r.font.size=Pt(size); r.font.name='Arial'; r.font.color.rgb=RGBColor.from_string(color)
    def pic(s,path,x,y,w,h):
        from PIL import Image
        iw,ih=Image.open(path).size; k=min(w/iw,h/ih); s.s.shapes.add_picture(path,Cm(x+(w-iw*k)/2),Cm(y+(h-ih*k)/2),Cm(iw*k),Cm(ih*k))
    def legend(s,x,y,items):
        for f,t in items:
            s.box(x,y,.55,.4,'',fill=f); s.text(x+.75,y-.1,6,.6,t,size=11); x+=1.3+len(t)*.21
    def line(s,x1,y1,x2,y2,head=True):
        c=s.s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT,Cm(x1),Cm(y1),Cm(x2),Cm(y2)); st=c._element.find(qn('p:style')); st is not None and c._element.remove(st); c.line.width=Pt(1.25); c.line.color.rgb=RGBColor.from_string(LINE)
        if head:
            t=etree.SubElement(c.line._get_or_add_ln(),qn('a:tailEnd')); t.set('type','triangle'); t.set('w','med'); t.set('len','med')
        return c
    def save(s,name,out):
        d=os.path.join(out,'pptx'); os.makedirs(d,exist_ok=True); f=os.path.join(d,name+'.pptx'); s.p.save(f)
        so=glob.glob('/root/.claude/skills/synced/*/docx/scripts/office/soffice.py')[0]
        subprocess.run(['python3',so,'--headless','--convert-to','pdf','--outdir','/tmp',f],check=True,capture_output=True)
        subprocess.run(['pdftoppm','-r','400','-png','-singlefile',f'/tmp/{name}.pdf',os.path.join(out,name)],check=True)
