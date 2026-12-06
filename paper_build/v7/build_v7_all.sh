#!/usr/bin/env bash
# Full build of v7 on the rule of at least 16 valid answers. Run from working_v7/.
# 1 text from v6 + edits; 2 tables rebuilt from a16/analysis outputs (validated against the 17-rule outputs);
# 3 numbers in the prose; 4 Word and PDF; 5 review page; 6 LaTeX for Overleaf (pdfLaTeX).
set -euo pipefail
(cd paper && python3 ../code/build_v7_text.py)
python3 code/regen_tables_16.py --apply | tail -1
python3 code/apply16_text.py
(cd paper && pandoc paper_values_euromaidan_en_v7.md -o paper_values_euromaidan_en_v7.docx --resource-path=.)
D=$PWD/paper
osascript <<OSA >/dev/null
with timeout of 900 seconds
tell application "Microsoft Word"
  open POSIX file "$D/paper_values_euromaidan_en_v7.docx"
  set d to active document
  save as d file name "$D/paper_values_euromaidan_en_v7.pdf" file format format PDF
  try
    close every document saving no
  end try
end tell
end timeout
OSA
python3 review/build_review_editor.py paper/paper_values_euromaidan_en_v7.md paper/figures review/euromaidan_review_editor_v7.html values_euromaidan_v7 | tail -1
O=overleaf; rm -rf $O; mkdir -p $O/figures
tail -n +2 paper/paper_values_euromaidan_en_v7.md > scratch16/body.md
(cd paper && pandoc ../scratch16/body.md -s -o ../$O/main.tex --shift-heading-level-by=-1 -M title="Less Power, More Openness: Values Shift in Ukraine" -M date="" -V documentclass=article -V fontsize=12pt -V papersize=a4 -V geometry:margin=2.5cm -V linestretch=1.5 --resource-path=.)
rm scratch16/body.md
python3 - <<'PY'
p='overleaf/main.tex'; s=open(p,encoding='utf8').read()
s=s.replace('\\begin{document}', open('code/overleaf_header.tex').read()+'\\begin{document}',1); open(p,'w',encoding='utf8').write(s)
PY
cp paper/figures/*.png $O/figures/
for f in $O/figures/*.png; do w=$(sips -g pixelWidth "$f" | awk '/pixelWidth/{print $2}'); [ "$w" -gt 2400 ] && sips -Z 2400 "$f" >/dev/null; done
printf 'Main file main.tex; compiler pdfLaTeX.\n' > $O/README.txt
rm -f overleaf_v7.zip; (cd $O && zip -qr ../overleaf_v7.zip .)
echo built
