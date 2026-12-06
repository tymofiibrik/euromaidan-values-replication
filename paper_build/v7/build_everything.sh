#!/usr/bin/env bash
# v7 from start to end: main files, Chicago versions, submission package. Run from working_v7/.
set -euo pipefail
./code/build_v7_all.sh
./code/build_chicago_v7.sh
python3 code/make_submission_v7.py
(cd paper && pandoc ../submission/manuscript.md --citeproc --bibliography=../chicago/references.bib -M nocite='@*' -M link-citations=false --resource-path=. -o ../submission/manuscript.docx \
 && pandoc ../submission/manuscript_anonymous.md --citeproc --bibliography=../chicago/anon/references_anon.bib -M nocite='@*' -M link-citations=false --resource-path=. -o ../submission/manuscript_anonymous.docx \
 && pandoc ../submission/title_page.md -o ../submission/title_page.docx)
echo ALL-BUILT
