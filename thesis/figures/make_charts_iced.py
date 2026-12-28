"""Datenbilder 5.2, 5.4, 5.6 im Stil des ICED-Papers; Werte unverändert aus make_fig_5_2_5_4_5_5.py. Breite 16,5 cm, Schrift 11/12 pt."""
import re,matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt; from matplotlib.lines import Line2D
import figstyle
src=open("make_fig_5_2_5_4_5_5.py",encoding="utf-8").read()
ns={}
exec(src[src.index("cfg = ["):src.index("fig, axes")],ns); exec(src[src.index("causes = ["):src.index("fig, ax = plt.subplots(figsize=(16 * CM, 4.4")],ns)
exec(src[src.index("pts = ["):src.index("fig, ax = plt.subplots(figsize=(16 * CM, 6.5")],ns)
B,D,L,OR="#00519E","#3E444C","#787271","#F4A26B"; CM=1/2.54; F,S=12,11
plt.rcParams.update({"font.size":S,"axes.edgecolor":L,"axes.linewidth":.8,"xtick.color":"black","ytick.color":"black","xtick.labelsize":S,"ytick.labelsize":S})
def clean(ax,g):
    ax.grid(axis=g,color="#D9D9D9",lw=.6); ax.set_axisbelow(True); ax.spines[["top","right"]].set_visible(False); ax.tick_params(length=2)
def save(fig,n):
    for e in("png","svg","pdf"): fig.savefig(f"{n}.{e}",dpi=400)
    plt.close(fig)
# 5.2
short={"Claude Haiku 4.5 (PDF)":"Claude Haiku 4.5\n(PDF)","Gemini 2.5 Flash (PDF)":"Gemini 2.5 Flash\n(PDF)","Gemini 2.5 Pro (PDF)":"Gemini 2.5 Pro\n(PDF)","GPT-5.5 (image)":"GPT-5.5\n(image)","DeepSeek-V4-Flash (text)":"DeepSeek-V4-Flash\n(text)"}
lab=["Human annotators"]+ns["cfg"]; ys=list(range(len(lab)))[::-1]
fig,axes=plt.subplots(1,3,figsize=(16.5*CM,9.6*CM),sharey=True,gridspec_kw=dict(width_ratios=[1,1,1.35]))
for k,ax in enumerate(axes):
    ax.axvline(ns["hum"][k][0],color=D,lw=1,ls=(0,(3,2)),zorder=1)
    for y,n in zip(ys,lab):
        h=n==lab[0]; m,l,u=ns["hum"][k] if h else ns["acc"][n][k]; c=D if h else B
        ax.plot([l,u],[y,y],color=c,lw=2.2,solid_capstyle="butt",zorder=2); ax.plot(m,y,"s",ms=7.5,color=c,mec="white",mew=.8,zorder=3,clip_on=False)
    ax.set_xlim(*ns["xr"][k]); ax.set_xticks([80,90,100] if k<2 else [60,70,80,90,100]); ax.set_title(ns["titles"][k].replace(" (","\n("),fontsize=F,fontweight="bold",pad=6); clean(ax,"x"); ax.set_xlabel("Accuracy (%)",fontsize=S)
axes[0].set_yticks(ys); axes[0].set_yticklabels([short.get(n,n) for n in lab],fontsize=S); axes[0].set_ylim(-.6,len(lab)-.4)
fig.tight_layout(pad=.3,w_pad=.9,rect=(0,.095,1,1))
fig.legend(handles=[Line2D([],[],color=B,marker="s",ms=7,lw=0,label="Accuracy"),Line2D([],[],color=B,lw=2.2,label="95 % BCa interval"),Line2D([],[],color=D,lw=1,ls=(0,(3,2)),label="Human accuracy")],loc="lower center",ncol=3,frameon=False,fontsize=S,handlelength=1.8,columnspacing=2)
save(fig,"fig_5_2_accuracy_ci_v2")
# 5.4
fig,ax=plt.subplots(figsize=(16.5*CM,6.2*CM)); c=ns["causes"]; yy=list(range(len(c)))[::-1]
for y,(n,v) in zip(yy,c): ax.barh(y,v,height=.62,color=B); ax.text(v+.6,y,str(v),va="center",fontsize=F,fontweight="bold")
ax.set_yticks(yy); ax.set_yticklabels([n.replace("inconsistent doc","inconsistent\ndoc") for n,_ in c],fontsize=S); ax.set_xlim(0,46); ax.set_xlabel("Assemblies (n = 77)",fontsize=S); clean(ax,"x"); fig.tight_layout(pad=.3); save(fig,"fig_5_4_error_causes_v2")
# 5.6
off={"DeepSeek-V4-Flash (text)":(8,9,"left"),"Gemini 2.5 Flash (PDF)":(8,-10,"left"),"Gemini 2.5 Pro (PDF)":(-8,9,"right"),"Claude Haiku 4.5 (PDF)":(-8,-11,"right"),"GPT-5.5 (image)":(9,0,"left"),"Claude Opus 4.8 (PDF, single run)":(14,-19,"right")}
fig,ax=plt.subplots(figsize=(16.5*CM,8.6*CM)); ax.axhspan(86.4,91.7,color="#EDEDED",lw=0,zorder=0); ax.axhline(89.3,color=D,lw=1,ls=(0,(3,2)),zorder=1); ax.text(.47,89.05,"Human annotators (89.3 %)",fontsize=S,color=D,va="top",ha="right")
for n,x,a,single,_ in ns["pts"]:
    ax.plot(x,a,"s",ms=8,color="white" if single else B,mec=B,mew=1.5,zorder=3); o=off[n]; ax.annotate(n,(x,a),xytext=o[:2],textcoords="offset points",fontsize=S,ha=o[2],va="center")
ax.set_xscale("log"); ax.set_xlim(.0025,.5); ax.set_ylim(86,99); ax.set_xticks([.005,.01,.02,.05,.1,.2]); ax.set_xticklabels(["0.005","0.01","0.02","0.05","0.1","0.2"]); ax.minorticks_off(); ax.set_xlabel("Cost per assembly (USD, log scale)",fontsize=S); ax.set_ylabel("Accuracy (%)",fontsize=S); clean(ax,"both"); fig.tight_layout(pad=.3); save(fig,"fig_5_6_cost_accuracy_v2")
