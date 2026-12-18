import re,os
W='/tmp/w29/new/word/'
d=open(W+'document.xml',encoding='utf-8').read()
refs=set(re.findall(r'<w:commentReference w:id="(\d+)"',d))
bs=set(re.findall(r'<w:bookmarkStart w:id="(\d+)"',d)); be=set(re.findall(r'<w:bookmarkEnd w:id="(\d+)"',d))
for i in bs-be: d=re.sub(r'<w:bookmarkStart w:id="%s"[^>]*/>'%i,'',d)
open(W+'document.xml','w',encoding='utf-8').write(d)
c=open(W+'comments.xml',encoding='utf-8').read()
rem_para=set(); kept=0
def f(m):
    global kept
    cid=m.group(1)
    if cid in refs: kept+=1; return m.group(0)
    rem_para.update(re.findall(r'w14:paraId="([0-9A-F]+)"',m.group(0))); return ''
c=re.sub(r'<w:comment w:id="(\d+)".*?</w:comment>',f,c,flags=re.S)
open(W+'comments.xml','w',encoding='utf-8').write(c)
durable=set()
if os.path.exists(W+'commentsIds.xml'):
    x=open(W+'commentsIds.xml',encoding='utf-8').read()
    for m in re.finditer(r'<w16cid:commentId w16cid:paraId="([0-9A-F]+)" w16cid:durableId="([0-9A-F]+)"\s*/>',x):
        if m.group(1) in rem_para: durable.add(m.group(2))
    x=re.sub(r'<w16cid:commentId w16cid:paraId="([0-9A-F]+)"[^>]*/>',lambda m:'' if m.group(1) in rem_para else m.group(0),x)
    open(W+'commentsIds.xml','w',encoding='utf-8').write(x)
if os.path.exists(W+'commentsExtended.xml'):
    x=open(W+'commentsExtended.xml',encoding='utf-8').read()
    x=re.sub(r'<w15:commentEx w15:paraId="([0-9A-F]+)"[^>]*/>',lambda m:'' if m.group(1) in rem_para else m.group(0),x)
    open(W+'commentsExtended.xml','w',encoding='utf-8').write(x)
if os.path.exists(W+'commentsExtensible.xml'):
    x=open(W+'commentsExtensible.xml',encoding='utf-8').read()
    x=re.sub(r'<w16cex:commentExtensible w16cex:durableId="([0-9A-F]+)".*?(?:/>|</w16cex:commentExtensible>)',lambda m:'' if m.group(1) in durable else m.group(0),x,flags=re.S)
    open(W+'commentsExtensible.xml','w',encoding='utf-8').write(x)
print('kept',kept,'removed paras',len(rem_para),'durable',len(durable))
