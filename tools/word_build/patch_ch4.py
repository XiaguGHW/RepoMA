# Kap. 4 (bleibt aus der Word-Vorlage): kleine Textergänzungen aus chapter_4.md nachziehen
import re
W='/tmp/w29/new/word/document.xml'
d=open(W,encoding='utf-8').read()
key='resolved the disagreement only in E2.'
add=' In Chapter 5, regimes E1 and E2 are combined as unambiguous assemblies and regime M is referred to as ambiguous.'
if add.strip() not in d:
    i=d.index(key); j=d.index('</w:r>',i)+len('</w:r>')
    r0=d.rfind('<w:r>',0,i); r0b=d.rfind('<w:r ',0,i); r0=max(r0,r0b)
    rpr=re.search(r'<w:rPr>.*?</w:rPr>',d[r0:i],re.S)
    d=d[:j]+'<w:r>'+(rpr.group(0) if rpr else '')+'<w:t xml:space="preserve">'+add+'</w:t></w:r>'+d[j:]
    open(W,'w',encoding='utf-8').write(d); print('Kap. 4 ergänzt')
else: print('schon vorhanden')

# 21.12.: Kapiteleinleitung verkürzt – erste Referenz hier, endgültige Referenz in 5.2
d=open(W,encoding='utf-8').read()
for a,b in [('This chapter describes how this reference was established for the investigated assemblies. The ground truth was developed through an iterative process in which initial labels based on the assembly designations and documentation were revised using the results of a labeling workshop and a subsequent review against the codebook. First, the codebook',
             'This chapter describes how a first reference was established for the investigated assemblies; the final reference against which the classifications are evaluated is established in Section 5.2. First, the codebook'),
            ('for the LLM experiments in Chapter 5, where a final review of the ground truth is also described.',
             'for the LLM experiments in Chapter 5.')]:
    if a in d: d=d.replace(a,b,1); print('ersetzt:',a[:40])
open(W,'w',encoding='utf-8').write(d)

# 21.12.: einheitliche Begriffe in Kap. 4 (initial labels / first reference / final reference; kein "ground truth" im Fließtext)
d=open(W,encoding='utf-8').read()
for a,b in [
 ('serve as the basis for correcting the preliminary ground truth, which consisted of the initial labels assigned before the workshop.','serve as the basis for correcting the initial labels assigned before the workshop.'),
 ('covering the outcome of the ground truth review and the resulting distribution of ambiguity regimes,','covering the outcome of the review and the resulting distribution of ambiguity regimes,'),
 ('All results refer to the ground truth before the LLM experiments; its final revision is described in Chapter 5.','All results refer to the first reference; the final reference is described in Section 5.2.'),
 ('Ground Truth Review and Regime Distribution','First Reference and Regime Distribution'),
 ('and that the reviewed ground truth provides a suitable reference for the LLM experiments in Chapter 5.','and that the first reference provides a suitable basis for the LLM experiments in Chapter 5.'),
 ('They provide the reference labels, the basis for distinguishing','They provide the first reference, the basis for distinguishing'),
 ('as it is calculated against the final reference labels.','as it is calculated against the final reference.'),
 ('against the final reference labels, compares it with the human annotators','against the final reference, compares it with the human annotators'),
 ('In the final reference used in Chapter 5, 105 of the 185 evaluated assemblies fall into regime E1, 53 into E2 and 27 into M (Section 5.2).','The distribution in the final reference used in Chapter 5 is reported in Section 5.2.')]:
    if a in d: d=d.replace(a,b); print('ersetzt:',a[:40])
open(W,'w',encoding='utf-8').write(d)

# 21.12.: 4.1 – Verweis auf das eingereichte ICED-Paper (Literaturfeld später ggf. per Zotero ersetzen)
d=open(W,encoding='utf-8').read()
a='distinctions between handling devices in the literature (Hesse &amp; Malisa, 2024).'
if a in d and 'also described in Fastabend et al. (2027)' not in d:
    d=d.replace(a,a+' The development of the codebook is also described in Fastabend et al. (2027).',1); print('4.1 Verweis ergänzt')
open(W,'w',encoding='utf-8').write(d)

# 21.12.: 4.1.1 Überleitung + Gantry-Test (a)-(c); 4.1.2 Bedingungen nicht wiederholt
d=open(W,encoding='utf-8').read()
i=d.index('nit class covers assemblies that perform a motion sequence'); k=d.rindex('The Combined ',0,i)
assert i-k<600
if 'Three of the classes are explained' not in d:
    d=d[:k]+'Table 4.1 lists the criterion and main function of each class. Three of the classes are explained in more detail here, as they cannot be identified from the actuator counts alone or are easily confused with other classes. '+d[k:]; print('4.1.1 Überleitung ergänzt')
for a,b in [('only if it passes the gantry test: its linear axes are orthogonal and span a Cartesian workspace, at least two of them are horizontal (X and Y), and the first horizontal axis (X) is guided on both sides, so that both ends of the Y-axis are guided along X (portal or bridge structure).', 'only if it passes the gantry test, which comprises three conditions: (a) its linear axes are orthogonal and span a Cartesian workspace; (b) at least two of them are horizontal (X and Y); and (c) the first horizontal axis (X) is guided on both sides. In such a portal or bridge structure, both ends of the Y-axis are guided along X.'), ('are classified as Gantry only if the axes are orthogonal, at least two of them are horizontal and the first horizontal axis is guided on both sides; otherwise,', 'are classified as Multi-axis system (Gantry) only if they pass the gantry test (Section 4.1.1); otherwise,')]:
    if a in d: d=d.replace(a,b); print('ersetzt:',a[:40])
open(W,'w',encoding='utf-8').write(d)


def ersetze(d,a,b):
    """Ersetzt a durch b, auch wenn der Text in Word auf mehrere Runs verteilt ist."""
    n=0
    while a[n:n+1] and a[n:n+1]==b[n:n+1]: n+=1
    m=0
    while m<min(len(a),len(b))-n and a[-1-m]==b[-1-m]: m+=1
    for pm in re.finditer(r'<w:p[ >].*?</w:p>',d,re.S):
        ts=list(re.finditer(r'(<w:t(?: [^>]*)?>)([^<]*)(</w:t>)',pm.group(0)))
        full=''.join(t.group(2) for t in ts); k=full.find(a)
        if k<0: continue
        s0,s1,new=k+n,k+len(a)-m,b[n:len(b)-m]
        out=[]; last=0; pos=0; par=pm.group(0); done=False
        for t in ts:
            x=t.group(2); l0,l1=pos,pos+len(x); pos=l1
            y=x
            if l0<=s0<=l1 and not done:
                y=x[:s0-l0]+new+x[max(0,min(len(x),s1-l0)):]; done=True
            elif l0<s1 and l1>s0: y=x[max(0,min(len(x),s1-l0)):] if l0>=s0 else x
            out.append(par[last:t.start()]+'<w:t xml:space="preserve">'+y+'</w:t>'); last=t.end()
        print('ersetzt:',a[:50])
        return d[:pm.start()]+''.join(out)+par[last:]+d[pm.end():]
    print('FEHLT:',a[:50]); return d

# 21.12.: Kurzform "Multi-axis system" im Fließtext von Kap. 4 (volle Bezeichnung nur bei Erstnennung und in Tabellen/Abbildungen)
d=open(W,encoding='utf-8').read()
for a,b in [('An assembly is assigned to Multi-axis system (Gantry) only if', 'An assembly is assigned to Multi-axis system only if'), ('are classified as Multi-axis system (Gantry) only if', 'are classified as Multi-axis system only if'), ('once to Linear unit and once to Multi-axis system (Gantry)', 'once to Linear unit and once to Multi-axis system'), ('followed by Multi-axis system (Gantry) and', 'followed by Multi-axis system and')]:
    d=ersetze(d,a,b)
open(W,'w',encoding='utf-8').write(d)

# 21.12.: 4.1.1 None of the classes – klarer formuliert
d=open(W,encoding='utf-8').read()
d=ersetze(d,'This class makes the coverage of the scheme measurable. It is explicitly not intended as an alternative for difficult or ambiguous cases.','This class must not be used merely because an assembly is difficult to classify or several classes seem possible.')
open(W,'w',encoding='utf-8').write(d)

# 21.12.: Stückliste zuerst nennen (4.1.2, 4.3, 4.4)
d=open(W,encoding='utf-8').read()
for a,b in [('such as the 3D view, the drawing or the bill of materials.', 'such as the bill of materials, the 3D view or the drawing.'), ('such as the 3D view, the drawing or the bill of materials.', 'such as the bill of materials, the 3D view or the drawing.'), ('such as the 3D view, the drawing and the bill of materials.', 'such as the bill of materials, the 3D view and the drawing.')]: d=ersetze(d,a,b)
open(W,'w',encoding='utf-8').write(d)

# 22.12.: Roboter-Beispiele präzisiert (4.1.2 Grenzfall 6.5; 4.5.2)
d=open(W,encoding='utf-8').read()
for a,b in [('An articulated robot on an additional linear axis, in contrast,', 'An articulated robot mounted on a linear travel axis, in contrast,'), ('because the robot arms featured a vertical lifting mechanism at the end-effector, adding a linear motion to the rotary joints.', 'because the robot arms have a vertical stroke at their end, which adds a linear motion to the rotary joints.')]: d=ersetze(d,a,b)
open(W,'w',encoding='utf-8').write(d)

# 22.12.: 4.2 – Wiederholung (steht bereits in 3.1) gestrichen
d=open(W,encoding='utf-8').read()
d=ersetze(d,'In line with the research project outlined in Section 1.1, the investigation focuses on handling technology, as handling assemblies constitute a central part of the special-purpose machinery developed at BMG. The assemblies were selected','The assemblies were selected')
open(W,'w',encoding='utf-8').write(d)

# 22.12.: 4.2 – Auswahlkriterium: mindestens CAD-Screenshots; geklärte gelbe Markierungen entfernen
d=open(W,encoding='utf-8').read()
for a,b in [('Assemblies were eligible for selection only if CAD data, a technical drawing and a structured bill of materials were available. In addition, data sheets of the actuators that determine the main function, such as drives, are available for the majority of assemblies. As a result, the amount of supplementary documentation varies', 'Assemblies were eligible for selection only if at least CAD screenshots, a technical drawing and a bill of materials were available. In addition, data sheets of the actuators that determine the main function, such as drives, are available for the majority of assemblies. As a result, the amount of supplementary documentation varies'), ('For each assembly, the available material comprises the German and English designations, at least five CAD screenshots (one isometric view and four views taken from the corners of the assembly), technical drawings, bills of materials and data sheets.', 'For each assembly, the material comprises the German and English designations, at least five CAD screenshots (one isometric view and four views taken from the corners of the assembly), technical drawings and bills of materials, supplemented by data sheets where available.')]: d=ersetze(d,a,b)
def _hl(m):
    t=re.sub(r'<[^>]+>','',m.group(0))
    if t.strip()=='[citation]': return m.group(0)
    if t.strip() and t.strip() in 'The second batch was compiled to improve the balance among classes in the overall dataset.': return m.group(0)
    return re.sub(r'<w:highlight w:val="yellow"/>','',m.group(0))
d=re.sub(r'<w:r[ >](?:(?!</w:r>).)*?</w:r>',_hl,d,flags=re.S)
open(W,'w',encoding='utf-8').write(d)

# 22.12.: 4.2 – zweiter Batch bestätigt; letzte gelbe Markierung entfernen
d=open(W,encoding='utf-8').read()
d=ersetze(d,'The second batch was compiled to improve the balance among classes in the overall dataset.','The second batch was compiled with a specified number of assemblies per class to improve the balance among classes in the overall dataset.')
d=re.sub(r'<w:highlight w:val="yellow"/>(?!(?:(?!</w:r>).)*\[citation\])','',d,flags=re.S)  # [citation] bleibt gelb
open(W,'w',encoding='utf-8').write(d)

# 22.12.: 4.2 – zwei Sätze zusammengeführt
d=open(W,encoding='utf-8').read()
d=ersetze(d,'The dataset provides a common test basis for the human classification reported in this chapter and the LLM experiments in Chapter 5. Using an identical basis ensures that human and model classifications can be compared directly.','The dataset serves as the common basis for the human classification in this chapter and the LLM experiments in Chapter 5, so that both can be compared directly.')
open(W,'w',encoding='utf-8').write(d)

# 22.12.: 4.2 – Absatz zur Dokumentation in den Absatz zu den Auswahlkriterien integriert
d=open(W,encoding='utf-8').read()
d=ersetze(d,'a technical drawing and a bill of materials were available. In addition, data sheets','a technical drawing and a bill of materials were available. For each assembly, there are at least five screenshots, one isometric view and four views taken from the corners, as well as the German and English designations. Technical drawings and bills of materials that were not available in DFC were generated manually by the author from the engineering data in Teamcenter. In addition, data sheets')
for pm in re.finditer(r'<w:p[ >](?:(?!</w:p>).)*</w:p>',d,re.S):
    if re.sub(r'<[^>]+>','',pm.group(0)).startswith('The documentation of the assemblies was collected from Teamcenter'):
        keep=''.join(re.findall(r'<w:(?:commentRange(?:Start|End)|bookmark(?:Start|End))[^>]*/>',pm.group(0)))
        print('Absatz gelöscht; Marken:',keep or '-')
        assert not keep and 'commentReference' not in pm.group(0)
        d=d[:pm.start()]+d[pm.end():]; break
else: print('FEHLT: Absatz Dokumentation')
open(W,'w',encoding='utf-8').write(d)

# 22.12.: 4.3 – Revision der Labels: Workshop-Ergebnisse und Prüfung gegen das Codebook
d=open(W,encoding='utf-8').read()
d=ersetze(d,'The recorded classifications serve as the basis for correcting the initial labels assigned before the workshop.','The recorded classifications were one basis for revising the initial labels assigned before the workshop; in addition, the labels were reviewed against the codebook (Section 4.4).')
open(W,'w',encoding='utf-8').write(d)

# 22.12.: 4.3 – kein Zeitdruck: nur Workshopdauer fest, keine Mindestzahl an Baugruppen
d=open(W,encoding='utf-8').read()
d=ersetze(d,'using Teamcenter and DFC for further research where required, with a time budget of approximately two minutes per assembly. Participants each classified','using Teamcenter and DFC for further research where required. The codebook gave approximately two minutes per assembly as a guideline, but only the length of the session was fixed; participants did not have to complete a certain number of assemblies, which was intended to avoid errors caused by time pressure. Participants each classified')
open(W,'w',encoding='utf-8').write(d)

# 22.12.: 4.3 – Teilnehmende: 6 Engineers (inkl. 2 Promovierende), 10 Studierende (wie ICED)
d=open(W,encoding='utf-8').read()
d=ersetze(d,'involved 16 participants, including four engineers and 12 students.','involved 16 participants: six engineers and ten students.')
open(W,'w',encoding='utf-8').write(d)

# 22.12.: 4.3 – individuell randomisierte Reihenfolge
d=open(W,encoding='utf-8').read()
d=ersetze(d,'with five to ten participants independently classifying each assembly.','with five to ten participants independently classifying each assembly. The assemblies were presented to each participant in an individually randomised order, so that effects of sequence and fatigue did not always fall on the same assemblies.')
open(W,'w',encoding='utf-8').write(d)

# 22.12.: 4.4 – Beispiele zu Abb. 4.4 jeweils dem Regime zugeordnet
d=open(W,encoding='utf-8').read()
for a,b in [('to the same class, and the review confirmed that classification. For', 'to the same class, and the review confirmed that classification; the assembly therefore belongs to regime E1. For'), ('so the codebook leads to None of the classes. A secondary', 'so the codebook leads only to None of the classes; the assembly therefore belongs to regime E2. A secondary'), ('Both classes were therefore allowed.', 'Both classes were therefore allowed, and the assembly belongs to regime M.')]: d=ersetze(d,a,b)
open(W,'w',encoding='utf-8').write(d)

# 22.12.: 4.4 – nominale Daten erklärt
d=open(W,encoding='utf-8').read()
d=ersetze(d,'and it is defined for nominal data such as functional classes.','and it can be applied to nominal data, that is, categories without an inherent order, such as functional classes.')
open(W,'w',encoding='utf-8').write(d)

# 22.12.: 4.4 – Formulierung
d=open(W,encoding='utf-8').read()
d=ersetze(d,'The workshop required these properties because each assembly was classified by five to ten participants and the group of participants varied across assemblies.','These properties match the workshop data, as each assembly was classified by five to ten participants and the group of participants varied across assemblies.')
open(W,'w',encoding='utf-8').write(d)

# 22.12.: 4.5.2 – Alpha (E1+E2) endgültig 0.808 (inkl. M: 0.751, nicht berichtet, Jonas Kommentar 27)
d=open(W,encoding='utf-8').read()
d=ersetze(d,'α was 0.806 when calculated for the assemblies in regimes E1 and E2.','α was 0.808 when calculated for the assemblies in regimes E1 and E2.')
open(W,'w',encoding='utf-8').write(d)

# 22.12.: 4.6 – Wiederholung zur Korrektheit gestrichen (steht in 2.6 und 5.2)
d=open(W,encoding='utf-8').read()
for pm in re.finditer(r'<w:p[ >](?:(?!</w:p>).)*</w:p>',d,re.S):
    if re.sub(r'<[^>]+>','',pm.group(0)).startswith('A classification therefore counts as correct'):
        ids=re.findall(r'<w:commentReference w:id="(\d+)"',pm.group(0))
        rest=re.findall(r'<w:(?:commentRange(?:Start|End)|bookmark(?:Start|End))[^>]*/>',pm.group(0))
        print('Absatz 4.6 gelöscht; Kommentare:',ids,'Marken:',rest)
        assert not ids and not rest
        d=d[:pm.start()]+d[pm.end():]; break
else: print('FEHLT: Absatz 4.6')
open(W,'w',encoding='utf-8').write(d)

# 22.12.: 4.1.2 – Kommentar Jonas #50: Einschätzung der Person, auch Aktoren und Achsanordnung
d=open(W,encoding='utf-8').read()
d=ersetze(d,'Unless the classifier can recognize the motion sequence unambiguously from the image, the designation and image must be supplemented','Unless the classifier judges that the motion sequence, including the actuators involved and the arrangement of the axes, can be recognized unambiguously from the image, the designation and image must be supplemented')
open(W,'w',encoding='utf-8').write(d)

# 22.12.: KI-Erklärung – vorläufige Fassung (Endfassung nach Rücksprache mit Jonas, siehe HANDOFF)
d=open(W,encoding='utf-8').read()
d=ersetze(d,'Claude (Anthropic) and Google Gemini were used for language improvement and translation as well as for creating and laying out the figures. Claude was also used to generate Python code for the LLM experiments and the data analysis.',
 'Google Gemini and Claude were used for language improvement and translation, for creating and laying out the figures, and for generating Python code for the LLM experiments and the data analysis.')
open(W,'w',encoding='utf-8').write(d)

# 22.12.: 4.1.2 – Verweis: zulässige Labels werden in 4.4 definiert
d=open(W,encoding='utf-8').read()
d=ersetze(d,'the reference allows several labels (Section 4.5.1).','the reference allows several labels (Section 4.4).')
open(W,'w',encoding='utf-8').write(d)

# 22.12.: 4.1 – Aufzählung der Handhabungsgeräte aus 2.1 übernommen
d=open(W,encoding='utf-8').read()
d=ersetze(d,'distinctions between handling devices in the literature','distinctions between handling devices in the literature, such as grippers, linear, swivelling and rotary units, gantry units and industrial robots')
open(W,'w',encoding='utf-8').write(d)
