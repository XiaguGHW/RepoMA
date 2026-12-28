import os; from iced_style import *
W=16.5; H=1.45; G=.42; X=[0,6.45,14.45]; WD=[6.2,7.75,2.05]
R=[('1  Introduction','Motivation, objective and\nresearch questions',''),
('2  State of the Art','Background, related work and\nresearch gap',''),
('3  Methodology','Situation at BMG and\nresearch approach',''),
('4  Classification Framework\nand Ground Truth','Codebook, annotation workshop and\nreference labels','RQ1'),
('5  Experimental Evaluation','Prompts, input representations and\ncomparison with human annotators','RQ2\nRQ3'),
('6  Discussion and\nConclusion','Answers, limitations, software\nprototype and outlook','RQ1–3')]
f=Fig(W,.8+len(R)*H+(len(R)-1)*G)
for x,w,t in zip(X,WD,('Chapter','Content','RQ')): f.box(x,0,w,.65,[(t,True)],fill=None,color=BLACK)
for i,(a,b,q) in enumerate(R):
    y=.8+i*(H+G)
    f.box(X[0],y,WD[0],H,[(l,True) for l in a.split('\n')],fill=BLUE)
    f.box(X[1],y,WD[1],H,[(l,False) for l in b.split('\n')],fill=BAND,color=BLACK)
    if q: f.box(X[2],y,WD[2],H,[(l,True) for l in q.split('\n')],fill=DARK,pad=.02)
    if i: f.line(X[0]+WD[0]/2,y-G,X[0]+WD[0]/2,y)
f.save('fig_1_1_structure_v2',os.path.dirname(os.path.abspath(__file__)))
