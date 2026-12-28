"""Schemabilder 3.1, 4.2, 4.3, 5.1, 6.1 im Stil des ICED-Papers (iced_style.py)."""
import os; from iced_style import *
O=os.path.dirname(os.path.abspath(__file__)); W=16.5
# 3.1
f=Fig(W,9.0); w,g=3.75,.42; X=[.12+i*(w+g) for i in range(4)]; h=1.75
f.box(0,0,W,3.2,'',fill=BAND); f.text(.12,.1,16,.7,'Chapter 4: Classification framework and ground truth',True)
for x,t,s,c in zip(X,('Codebook','Dataset','Workshop','Review'),('Seven classes\nand rules','199 assemblies','16 participants\nlabel assemblies','First reference\nand agreement'),(BLUE,BLUE,DARK,DARK)): f.tb(x,1.1,w,h,t,s,c)
for i in range(3): f.line(X[i]+w,1.1+h/2,X[i+1],1.1+h/2)
f.line(W/2,3.2,W/2,4.3)
f.box(0,4.3,W,3.75,'',fill=BAND); f.text(.12,4.4,16,.7,'Chapter 5: Experimental evaluation',True); y,h2=5.4,2.3
f.tb(X[0],y,2*w+g,h2,'LLM experiments','Six models, four prompt variants,\nthree input representations,\nten repeated runs'); f.tb(X[2],y,w,h2,'Final review','Final reference\nwith allowed\nlabels'); f.tb(X[3],y,w,h2,'Evaluation','Accuracy, errors,\ncost and time')
f.line(X[1]+w,y+h2/2,X[2],y+h2/2); f.line(X[2]+w,y+h2/2,X[3],y+h2/2)
f.legend(.12,8.4,[(DARK,'Process'),(BLUE,'Artifact')]); f.save('fig_3_1_research_approach_v3',O)
# 4.2
f=Fig(W,13.6); LW=5.4; cx=LW/2; TX=6.75
f.tb(0,0,LW,1.9,'Step 1','Identify the motion sequence\nand the main function')
f.line(cx,1.9,cx,2.5)
f.tb(0,2.5,LW,3.9,'Step 2','Count the actuators of the\nmain function: R (rotary)\nand T (translational)\nNot counted: auxiliary\nfunctions, end effectors,\nmanual axes',pad=.05)
f.line(cx,6.4,cx,7.1)
f.diamond(cx,8.75,LW,3.3,'Main function\ncovered by a\nclass definition?')
f.line(cx,10.4,cx,11.9); f.text(cx+.15,10.75,1.2,.6,'No',size=11)
f.tb(0,11.9,LW,1.7,'None of the classes',fill=BLUE)
f.text(TX,0,9.7,.7,'Step 3: Assign the class',True)
rl,cw,hh,rh,ty=1.55,(W-TX-1.55)/3,.8,1.12,.85; p=.05
f.box(TX,ty,rl-p,hh-p,'')
for j,t in enumerate(('T ≥ 2','T = 1','T = 0')): f.box(TX+rl+j*cw,ty,cw-(p if j<2 else 0),hh-p,[(t,True)])
C=[['Combined unit','Combined unit','Robot'],['Combined unit','Combined unit','Rotary unit'],['Case B','Linear unit','Case A']]
for i,t in enumerate(('R ≥ 2','R = 1','R = 0')):
    y=ty+hh+i*rh; f.box(TX,y,rl-p,rh-p,[(t,True)],pad=.01)
    for j in range(3):
        k=C[i][j].startswith('Case'); f.box(TX+rl+j*cw,y,cw-(p if j<2 else 0),rh-p,[(C[i][j],True)],fill=BAND if k else BLUE,color=BLACK if k else WHITE,size=11,pad=.02)
tb_=ty+hh+3*rh
f.path((LW,8.75),(6.25,8.75),(6.25,ty+hh+1.5*rh),(TX,ty+hh+1.5*rh)); f.text(5.42,8.05,.8,.6,'Yes',size=11)
bx,bw=TX,5.15; ax_,aw=TX+bw+.4,W-TX-bw-.4; y0=6.0
f.tb(bx,y0,bw,3.3,'Case B: gantry test','(a) Axes orthogonal\n(b) ≥ 2 horizontal axes (X, Y)\n(c) X-axis guided on\nboth sides',pad=.05)
f.tb(ax_,y0,aw,3.3,'Case A:\ngripping function?')
f.line(TX+rl+cw/2,tb_,TX+rl+cw/2,y0); f.line(TX+rl+2.5*cw,tb_,TX+rl+2.5*cw,y0)
def res(x,ww,a,t,l): f.line(x+ww/2,9.3,x+ww/2,11.9); f.text(x+ww/2+.12,10.2,1.6,.6,l,size=11); f.tb(x,11.9,ww,1.7,t,fill=BLUE,size=11,pad=.02)
v=(bw-.2)/2; res(bx,v,0,'Multi-axis\nsystem\n(Gantry)','Passed'); res(bx+v+.2,v,0,'Combined\nunit','Failed')
v=(aw-.2)/2; res(ax_,v,0,'Gripper','Yes'); res(ax_+v+.2,v,0,'None of the\nclasses','No')
f.save('fig_4_2_decision_logic_v3',O)
# 4.3
R=[('Provided for\neach assembly',DARK,[('Assembly ID','Identification number'),('Designation','English and German'),('Image','CAD view of the assembly')]),
('Entered by the\nparticipant',BLUE,[('Class*','One of the seven classes'),('Confidence*','Certain, rather certain,\nrather uncertain or uncertain'),('Second choice','If another class is plausible'),('Decisive source','If documents beyond the template\nwere used'),('Note','If uncertain, None of the classes\nor second choice')]),
('Recorded',DARK,[('Timestamp','Automatically for each entry')])]
rowh=lambda t:1.25 if '\n' in t else .8
Ht=.8+sum(rowh(t)+.06 for _,_,r in R for _,t in r)+.2*3+.6; f=Fig(W,Ht); y=0
f.text(3.95,0,4,.7,'Column',True); f.text(7.95,0,8,.7,'Content',True); y=.8
for t,c,r in R:
    hh=sum(rowh(q)+.06 for _,q in r)-.06; f.tb(0,y,3.6,hh,t,fill=c)
    for a,b in r:
        k=rowh(b); f.box(3.75,y,3.85,k,[(a,True)],fill=BAND,color=BLACK,align='l',pad=.2); f.box(7.66,y,W-7.66,k,[(l,False) for l in b.split('\n')],fill=BAND,color=BLACK,align='l',pad=.29); y+=k+.06
    y+=.2
f.text(0,y,8,.6,'* Mandatory field',size=11); f.save('fig_4_3_workshop_template_v2',O)
# 5.1
f=Fig(W,8.6); cw=6.6; cx=(W-cw)/2; sw=4.2; L=sw/2; Rr=W-sw/2
f.tb(cx,0,cw,1.0,'Codebook and documents',fill=BLUE)
f.tb(0,2.2,sw,1.5,'Human labels','from the workshops',BLUE); f.tb(W-sw,2.2,sw,1.5,'LLM labels','from the experiments',BLUE)
f.path((cx,.5),(L,.5),(L,2.2)); f.path((cx+cw,.5),(Rr,.5),(Rr,2.2)); f.line(W/2,1.0,W/2,4.2)
f.tb(cx,4.2,cw,2.1,'Blind review','382 assembly–label combinations,\ntwo reviewers in parallel,\nthird reviewer decides')
f.path((L,3.7),(L,5.25),(cx,5.25)); f.path((Rr,3.7),(Rr,5.25),(cx+cw,5.25)); f.line(W/2,6.3,W/2,7.1)
f.tb(cx,7.1,cw,1.5,'Final reference','allowed labels of each assembly',BLUE)
f.legend(0,7.7,[(DARK,'Process'),(BLUE,'Artifact')]); f.save('fig_5_1_reference_development_v2',O)
# 6.1
f=Fig(W,12.2); w,g=3.75,.42; X=[.12+i*(w+g) for i in range(4)]; h=2.0
f.box(0,0,W,6.0,'',fill=BAND); f.text(.12,.1,16,.7,'Interactive use: one assembly',True); y=2.4
for x,t,s,c in zip(X,('Select rule file','Select assembly','Read documents'),('Check and lock\nclasses and rules','Choose folder\nand documents','Summarise and\ncombine'),(BLUE,BLUE,DARK)): f.tb(x,y,w,h,t,s,c)
f.tb(X[3],1.2,w,h,'Classification','Class, reasons and\nsources; questions'); f.tb(X[3],3.6,w,h,'Comparison','Two to four models,\nsame question')
m=y+h/2; f.line(X[0]+w,m,X[1],m); f.line(X[1]+w,m,X[2],m); e=X[2]+w; k=e+.17
f.line(e,m,k,m,False); f.path((k,m),(k,2.2),(X[3],2.2)); f.path((k,m),(k,4.6),(X[3],4.6))
f.box(0,6.4,W,4.9,'',fill=BAND); f.text(.12,6.5,16,.7,'Batch use: many assemblies',True); y,h=7.6,2.9
for x,t,s,c in zip(X,('Select files','Choose settings','Classify batch','Evaluate results'),('Rule file (check\nand lock classes)\nand Excel list','PDF, image or text;\nmodel and number\nof runs','One result file\nper run','Metrics against\na reference'),(BLUE,BLUE,DARK,DARK)): f.tb(x,y,w,h,t,s,c)
for i in range(3): f.line(X[i]+w,y+h/2,X[i+1],y+h/2)
f.legend(.12,11.65,[(BLUE,'Step by the user'),(DARK,'Step by the assistant')]); f.save('fig_6_1_assistant_workflow_v2',O)
