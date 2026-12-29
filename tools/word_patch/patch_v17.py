"""Word der Nutzerin (29.12. 22:20) -> v1.7: Kapitel 6 = chapter_6_alternating_sentences.md, Anmerkung Tabelle 5.6, Abb. 4.4, Tippfehler. Aufruf: patch_v17.py SRC OUT"""
import os
_s=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'patch_v16.py')).read(); _s=_s.replace('os.path.abspath(__file__)',repr(os.path.abspath(__file__))); exec(_s[:_s.index('# 1.1 / 1.2')])
import re as _re
ok=lambda l:len(l)>40 and not _re.search('[\u4e00-\u9fff]',l) and l[0] not in '|#$`<>-*!'
A=[l.strip() for l in open(T+'chapter_6.md') if ok(l.strip() or '|')]; B=[l.strip() for l in open(T+'chapter_6_alternating_sentences.md') if ok(l.strip() or '|')]; assert len(A)==len(B),(len(A),len(B))
n6=lambda s:_re.sub(r'\s+',' ',norm(s)).strip()
key=lambda s:_re.sub(r'\(([^()]*?)\b(20\d\d)[a-z]\b([^()]*)\)',r'(\1\2\3)',n6(s)).replace('’',"'")
z6=0
for x,y in zip(A,B):
    c=[p for p in body if p.tag==W+'p' and key(txt(p))==key(x)]; assert len(c)==1,(len(c),x[:80])
    if x==y: continue
    p=c[0]; new_t=norm(y).replace('’',"'").replace('(Google Cloud, 2026)','(Google Cloud, 2026c)')
    build(p,[new_t],{}); z6+=1
print('Kapitel 6 Absaetze ersetzt',z6)
q=[p for p in body if p.tag==W+'p' and txt(p).startswith('Note: Token usage and cost')]; assert len(q)==1; settext(q[0],M('Note: All values are means per assembly over the 70'))
rels={_re.search(r'\bId="([^"]+)"',x)[1]:_re.search(r'Target="([^"]+)"',x)[1] for x in _re.findall(r'<Relationship [^>]*>',z.read('word/_rels/document.xml.rels').decode())}
def pic(c): ip=find(c).getprevious(); return ip,'word/'+rels[[e for e in ip.iter() if e.tag.endswith('}blip')][0].get(R+'embed')]
# Bilder: Abb. 4.4 neu, uebrige wieder in voller Aufloesung (Word hatte sie beim Speichern verkleinert)
C='/tmp/cad/neu/'; F=T+'figures/'
for c,f in [('Figure 1.1','fig_1_1_structure_v2.png'),('Figure 3.1','fig_3_1_research_approach_v3.png'),('Figure 4.1',C+'fig_4_1.png'),('Figure 4.2','fig_4_2_decision_logic_v3.png'),('Figure 4.3','fig_4_3_workshop_template_v2.png'),('Figure 4.4',C+'fig_4_4.png'),('Figure 5.1','fig_5_1_reference_development_v2.png'),('Figure 5.2','fig_5_2_accuracy_ci_v2.png'),('Figure 5.3','fig_5_3_konfusion_r3_iced.png'),('Figure 5.4','fig_5_4_error_causes_v2.png'),('Figure 5.5',C+'fig_5_5.png'),('Figure 5.6','fig_5_6_cost_accuracy_v2.png'),('Figure 6.1','fig_6_1_assistant_workflow_v2.png')]:
    ip,n=pic(c+':'); path=f if f[0]=='/' else F+f; w,h=Image.open(path).size; e=[x for x in ip.iter() if x.tag.endswith('}extent')][0]; assert abs(w/h-int(e.get('cx'))/int(e.get('cy')))<.02,(c,w/h); old=Image.open(io.BytesIO(z.read(n))).size
    print('  ',c,old,'->',(w,h)); new[n]=open(path,'rb').read()
for c,d in(('Figure 6.2:','Result of a classification in the Bosch Assembly Assistant'),('Figure E.1:','Distribution of the annotation time')):
    for x in pic(c)[0].iter():
        if x.tag.endswith('}docPr'): x.set('descr',d)
# Tippfehler: Gao (Feld und Liste), Antwort zu den Abbildungen
g=0
for x in root.iter(W+'instrText',W+'t'):
    if 'calssification' in (x.text or ''): x.text=x.text.replace('calssification','classification'); g+=1
print('Gao',g)
cc=etree.fromstring(z.read('word/comments.xml')); o=[c for c in cc if 'Scrennshot' in txt(c)]; assert len(o)==1; ts=list(o[0].iter(W+'t')); ts[0].text='Abbildungen einheitlich neu erstellt. Ausnahmen: Abb. 5.3 (Konfusionsmatrix) und Abb. 6.2 (Screenshot)'; [setattr(t,'text','') for t in ts[1:]]
new['word/comments.xml']=etree.tostring(cc,xml_declaration=True,encoding='UTF-8',standalone=True)
z1=allz(); assert len(z1)==len(z0) and not dropped; assert com0==len(list(root.iter(W+'commentReference'))); print('Zotero',len(z0),len(z1),'Kommentare',com0)
with zipfile.ZipFile(OUT,'w',zipfile.ZIP_DEFLATED) as o:
    for i in z.infolist():
        if i.is_dir(): continue
        d=etree.tostring(root,xml_declaration=True,encoding='UTF-8',standalone=True) if i.filename=='word/document.xml' else new.get(i.filename) or z.read(i.filename)
        o.writestr(i,d)
