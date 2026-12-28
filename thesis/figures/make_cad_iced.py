"""Abb. 4.1, 4.4, 5.5 im ICED-Stil. CAD-Bilder und Ergebnisse bleiben ausserhalb des Repos.
Aufruf: make_cad_iced.py ORDNER  (fig41.png, e1.png, e2.png, m.png, fig_5_5_examples_ohne_nr.png)"""
import sys,os; from iced_style import *; from PIL import Image,ImageChops
D=sys.argv[1]; O=os.path.join(D,'neu'); os.makedirs(O,exist_ok=True); W=16.5
def cut(src,b,n):
    im=Image.open(os.path.join(D,src)).convert('RGB').crop(b); bb=ImageChops.difference(im,Image.new('RGB',im.size,'white')).point(lambda v:255 if v>12 else 0).getbbox(); im.crop(bb).save(os.path.join(O,n)); return os.path.join(O,n)
def tile(f,x,y,w,h,p,t,bh=.95):
    b=f.box(x,y,w,h,'',fill=WHITE); b.line.color.rgb=RGBColor.from_string(DARK); b.line.width=Pt(1)
    for i,q in enumerate(p): k=(w-.3)/len(p); f.pic(q,x+.15+i*k+.05,y+.15,k-.1,h-bh-.3)
    f.box(x,y+h-bh,w,bh,[(l,i==0) for i,l in enumerate(t.split('\n'))],pad=.02,size=12)
s=2792/900
c=lambda x0,x1,y0,y1:(int(x0*s),int(y0*s),int(x1*s),int(y1*s))
P={'Gripper (N = 30)':[cut('fig41.png',c(56,156,38,172),'gr.png')],'Linear unit (N = 31)':[cut('fig41.png',c(235,430,25,177),'lu.png')],'Combined unit (N = 29)':[cut('fig41.png',c(462,655,24,177),'cu.png')],'Robot (N = 30)':[cut('fig41.png',c(690,882,24,177),'ro.png')],
'Rotary unit (N = 28)':[cut('fig41.png',c(8,275,316,460),'ru.png')],'Multi-axis system (N = 22)':[cut('fig41.png',c(308,575,316,460),'mas.png')],'None of the classes (N = 29)':[cut('fig41.png',c(605,712,316,460),'nc1.png'),cut('fig41.png',c(735,882,316,460),'nc2.png')]}
f=Fig(W,10.2); g=.2; w=(W-3*g)/4-.02; k=list(P.items())
for i,(t,p) in enumerate(k[:4]): tile(f,.03+i*(w+g),.03,w,4.9,p,t.replace(' (N','\n(N').replace('(N = ','N = ').replace(')',''),bh=1.2)
w=(W-2*g)/3-.02
for i,(t,p) in enumerate(k[4:]): tile(f,.03+i*(w+g),5.2,w,4.9,p,t.replace(' (N','\n(N').replace('(N = ','N = ').replace(')',''),bh=1.2)
f.save('fig_4_1',O)
# 4.4
H=['Example','Initial label','Participant\nvotes','Review finding','Allowed\nlabels','Regime']; B=[3.0,2.35,2.9,3.95,2.75,1.55]; p=.06
R=[('e1.png','Articulated robot','Robot','Robot (3/3)','Unanimous; label\nconsistent with\nthe codebook','Robot','E1'),
('e2.png','Mounting part','None of\nthe classes','None of the\nclasses (2/3)\nGripper (1/3)','Dissenting vote\nnot supported: no\ngripping function\n(R = 0, T = 0)','None of\nthe classes','E2'),
('m.png','Lifting unit','Linear unit','Linear unit\n(2/3)\nCombined\nunit (1/3)','Secondary rotary\ncomponent; both\nclasses consistent\nwith the codebook','Linear unit,\nCombined\nunit','M')]
X=[sum(B[:i]) for i in range(6)]; hh,rh=1.2,3.7; f=Fig(W,hh+3*rh)
for x,b,t in zip(X,B,H): f.box(x,0,b-(p if x<14.9 else 0),hh-p,[(l,True) for l in t.split('\n')],size=11,pad=.02)
for i,r in enumerate(R):
    y=hh+i*rh; h=rh-p
    f.box(0,y,B[0]-p,h,'',fill=BAND); f.pic(os.path.join(D,r[0]),.1,y+.1,B[0]-p-.2,h-.85); f.text(0,y+h-.7,B[0]-p,.6,r[1],size=11,align='c')
    for j in range(1,5): f.box(X[j],y,B[j]-p,h,[(l,j==4) for l in r[j+1].split('\n')],fill=BAND,color=BLACK,size=11,pad=.03)
    f.box(X[5],y,B[5],h,[(r[6],True)],fill=BLUE)
f.save('fig_4_4',O)
# 5.5
a=cut('fig_5_5_examples_ohne_nr.png',(0,0,950,1015),'a.png'); b=cut('fig_5_5_examples_ohne_nr.png',(960,0,1950,1015),'b.png')
f=Fig(W,9.6); w=(W-g)/2-.03
for x,q,t in((.03,a,'(a) Lifting unit'),(.03+w+g,b,'(b) Rotary unit')): tile(f,x,.03,w,9.5,[q],t)
f.save('fig_5_5',O)
