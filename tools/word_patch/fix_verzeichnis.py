"""Einzug im Abbildungs-/Tabellenverzeichnis und in Beschriftungen: nur Formatvorlagen, Text und Zotero-Felder bleiben unberührt."""
import sys,re,zipfile
src,out=sys.argv[1:3]; z=zipfile.ZipFile(src); s=z.read('word/styles.xml').decode()
def st(i,f):
    global s
    m=re.search(rf'<w:style [^>]*w:styleId="{i}".*?</w:style>',s,re.S); n=f(m.group(0)); assert n!=m.group(0),i; s=s.replace(m.group(0),n)
st('Abbildungsverzeichnis',lambda x:re.sub(r'<w:tab w:val="left"[^>]*/>','',re.sub(r'<w:ind [^>]*/>','<w:ind w:left="1191" w:right="567" w:hanging="1191"/>',x)))
st('Beschriftung',lambda x:re.sub(r'<w:tabs>.*?</w:tabs>','',re.sub(r'<w:ind [^>]*/>','<w:ind w:left="1191" w:hanging="1191"/>',x)))
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as o:
    for it in z.infolist():
        if not it.is_dir(): o.writestr(it, s.encode() if it.filename=='word/styles.xml' else z.read(it.filename))
