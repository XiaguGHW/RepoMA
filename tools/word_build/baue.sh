#!/bin/bash
# Kompletter Word-Build: [FASSUNG=ueberarbeitet] bash tools/word_build/baue.sh r41  -> /tmp/w29/r41.docx (braucht /tmp/w29/acc und /tmp/cad)
set -e
cp /home/claude/repoma/tools/word_build/*.py /tmp/w29/; cd /tmp/w29
for s in assemble prune swap_fig42 swap_figs_ch4 patch_ch4 patch_abbr patch_comments; do echo "== $s"; python3 $s.py | tail -3; done
cd new; rm -f ../$1.docx; zip -qXrDy ../$1.docx .
S=$(ls -d /root/.claude/skills/synced/*/docx | head -1); timeout 60 python3 $S/scripts/office/validate.py ../$1.docx | tail -1
