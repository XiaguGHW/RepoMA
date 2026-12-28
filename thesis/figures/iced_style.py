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
