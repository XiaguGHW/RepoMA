import sys; sys.path.insert(0,'.')  # im Ordner thesis/figures ausführen
from figstyle import *
fig,ax=canvas(8.6)
U=dict(fill="white",edge=MID); P=dict(fill=LIGHT,edge=DARK)
W=3.45; X=[0.1,4.22,8.34,12.45]
def b(x,y,h,t,s,k): 
    ax.add_patch(FancyBboxPatch((x,y),W,h,boxstyle="round,pad=0,rounding_size=0.12",fc=k["fill"],ec=k["edge"],lw=1.1,zorder=2))
    ax.text(x+W/2,y+h-0.55,t,ha="center",va="baseline",fontsize=9,fontweight="bold",zorder=3,linespacing=1.1)
    for i,l in enumerate(s.split("\n")): ax.text(x+W/2,y+0.62-0.37*i,l,ha="center",va="baseline",fontsize=8,color=GREY,zorder=3)
H=1.7
ax.text(0.1,8.3,"Interactive use: one assembly",fontsize=9.5,fontweight="bold",color=DARK,va="center")
y=5.1
b(X[0],y,H,"Select rule file","check and lock\nclasses and rules",U)
b(X[1],y,H,"Select assembly","choose folder\nand documents",U)
b(X[2],y,H,"Read documents","summarise and\ncombine",P)
b(X[3],y+0.95,H,"Classification","class, reasons, sources;\nfollow-up questions",P)
b(X[3],y-0.95,H,"Model comparison","same question to\ntwo to four models",P)
m=y+H/2
arrow(ax,(X[0]+W,m),(X[1],m)); arrow(ax,(X[1]+W,m),(X[2],m))
e=X[2]+W; mid=(e+X[3])/2
ax.plot([e,mid],[m,m],color=MID,lw=1.2,zorder=1); ax.plot([mid,mid],[m-0.95,m+0.95],color=MID,lw=1.2,zorder=1)
arrow(ax,(mid,m+0.95),(X[3],m+0.95)); arrow(ax,(mid,m-0.95),(X[3],m-0.95))
ax.plot([0.1,15.9],[3.75,3.75],color=LINE,lw=0.8,ls=(0,(4,3)))
ax.text(0.1,3.3,"Batch use: many assemblies",fontsize=9.5,fontweight="bold",color=DARK,va="center")
y=1.1;m=y+H/2
b(X[0],y,H,"Select files","rule file (lock classes)\nand Excel list",U)
b(X[1],y,H,"Choose settings","PDF, image or text;\nmodel, number of runs",U)
b(X[2],y,H,"Classify batch","one result file\nper run",P)
b(X[3],y,H,"Evaluate results","metrics against\na reference",P)
for i in range(3): arrow(ax,(X[i]+W,m),(X[i+1],m))
for x,k,t in((0.1,U,"step by the user"),(4.22,P,"step by the assistant")):
    ax.add_patch(FancyBboxPatch((x,0.3),0.6,0.36,boxstyle="round,pad=0,rounding_size=0.06",fc=k["fill"],ec=k["edge"],lw=1))
    ax.text(x+0.8,0.48,t,fontsize=8,color=GREY,va="center")
save(fig,"fig_6_1_assistant_workflow")
