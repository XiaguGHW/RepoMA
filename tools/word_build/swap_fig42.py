# ersetzt das eingebettete Bild von Abb. 4.2 (media/image2.png) durch die v2-Fassung, Breite 16,5 cm
import re, shutil
from PIL import Image
W='/tmp/w29/new/word/'
d=open(W+'document.xml',encoding='utf-8').read()
rels=open(W+'_rels/document.xml.rels').read()
rid=(re.search(r'Id="(rId\w+)"[^>]*Target="media/image2.png"',rels) or re.search(r'Target="media/image2.png"[^>]*Id="(rId\w+)"',rels)).group(1)
src='/home/claude/repoma/thesis/figures/fig_4_2_decision_logic_v2.png'
shutil.copy(src,W+'media/image2.png')
w,h=Image.open(src).size; cx=int(16.5*360000); cy=int(cx*h/w)
b=d.index(f'r:embed="{rid}"'); a=d.rfind('<w:drawing>',0,b); e=d.index('</w:drawing>',b)
seg=re.sub(r'<wp:extent cx="\d+" cy="\d+"/>',f'<wp:extent cx="{cx}" cy="{cy}"/>',d[a:e])
seg=re.sub(r'<a:ext cx="\d+" cy="\d+"/>',f'<a:ext cx="{cx}" cy="{cy}"/>',seg)
open(W+'document.xml','w',encoding='utf-8').write(d[:a]+seg+d[e:])
print('Abb. 4.2 ersetzt')
