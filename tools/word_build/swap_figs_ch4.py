# ersetzt in Kap. 4 die Abb. 4.1, 4.3 und 4.4; 4.1/4.4 enthalten CAD-Bilder und liegen nur lokal (/tmp/cad), nicht im Repo
import re, shutil
from pathlib import Path
from PIL import Image
W='/tmp/w29/new/word/'
d=open(W+'document.xml',encoding='utf-8').read()
rels=open(W+'_rels/document.xml.rels').read()
ids={re.search(r'Target="([^"]+)"',r).group(1):re.search(r'Id="([^"]+)"',r).group(1) for r in re.findall(r'<Relationship [^>]*>',rels)}
for media,src in [('image1.png','/tmp/cad/fig41.png'),('image3.png','/home/claude/repoma/thesis/figures/fig_4_3_workshop_template.png'),('image4.png','/tmp/cad/fig44.png')]:
    if not Path(src).exists(): print('FEHLT:',src); continue
    shutil.copy(src,W+'media/'+media)
    w,h=Image.open(src).size; cx=int(16.5*360000); cy=int(cx*h/w)
    b=d.index(f'r:embed="{ids["media/"+media]}"'); a=d.rfind('<w:drawing>',0,b); e=d.index('</w:drawing>',b)
    seg=re.sub(r'<(wp:extent|a:ext) cx="\d+" cy="\d+"/>',lambda m:f'<{m.group(1)} cx="{cx}" cy="{cy}"/>',d[a:e])
    seg=re.sub(r'<a:srcRect[^>]*/>','',seg)
    d=d[:a]+seg+d[e:]; print('ersetzt',media)
open(W+'document.xml','w',encoding='utf-8').write(d)
