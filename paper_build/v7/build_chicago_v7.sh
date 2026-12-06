#!/usr/bin/env bash
# Builds the Chicago author-date versions (named and anonymised): docx, PDF (via Word), Overleaf LaTeX with biblatex-chicago.
# Run from working_v7/ after paper/paper_values_euromaidan_en_v7.md is final.
set -euo pipefail
python3 code/make_bib_v7.py && python3 code/make_chicago_v7.py && python3 code/make_anon_v7.py
build() {  # $1 md  $2 bib  $3 outdir  $4 basename
  local md=$1 bib=$2 out=$3 base=$4
  mkdir -p "$out"
  (cd paper && pandoc "../$md" --citeproc --bibliography="../$bib" -M nocite='@*' -M link-citations=false \
      --resource-path=. -o "../$out/$base.docx")
  local D; D=$(cd "$out" && pwd)
  osascript <<OSA >/dev/null
with timeout of 900 seconds
tell application "Microsoft Word"
  open POSIX file "$D/$base.docx"
  set d to active document
  save as d file name "$D/$base.pdf" file format format PDF
  try
    close every document saving no
  end try
end tell
end timeout
OSA
  # LaTeX for Overleaf
  local L="$out/overleaf"; rm -rf "$L"; mkdir -p "$L/figures"
  tail -n +2 "$md" > "$out/body.md"
  (cd paper && pandoc "../$out/body.md" -s --biblatex -M nocite='@*' --bibliography=references.bib -o "../$L/main.tex" \
     --shift-heading-level-by=-1 -M title="Less Power, More Openness: Values Shift in Ukraine" -M date="" \
     -V documentclass=article -V fontsize=12pt -V papersize=a4 -V geometry:margin=2.5cm -V linestretch=1.5 --resource-path=.)
  rm "$out/body.md"
  cp "$bib" "$L/references.bib"
  python3 - "$L/main.tex" <<'PY'
import sys, re
p = sys.argv[1]; s = open(p, encoding='utf8').read()
s = s.replace('\\usepackage[]{biblatex}', '\\usepackage[authordate,backend=biber,doi=true,url=true,isbn=false]{biblatex-chicago}')
hdr = open('code/overleaf_header.tex').read()
s = s.replace('\\begin{document}', hdr + '\\begin{document}', 1)
# bibliography at the References heading, not at the end
s = s.replace('\\printbibliography\n', '')
s = re.sub(r'(\\section\{References\}\\label\{references\}\}\n)', lambda m: m.group(1) + '\n\\printbibliography[heading=none]\n', s)
s = re.sub(r'\\begin\{CSLReferences\}\{\d\}\{\d\}\n\\end\{CSLReferences\}\n', '', s)
assert s.count('\\printbibliography') == 1, s.count('\\printbibliography')
open(p, 'w', encoding='utf8').write(s)
PY
  cp paper/figures/*.png "$L/figures/"
  for f in "$L"/figures/*.png; do w=$(sips -g pixelWidth "$f" | awk '/pixelWidth/{print $2}'); [ "$w" -gt 2400 ] && sips -Z 2400 "$f" >/dev/null; done
  printf 'Main file main.tex; compiler pdfLaTeX; bibliography biblatex-chicago (author-date) with biber, from references.bib.\n' > "$L/README.txt"
  (cd "$L" && rm -f "../$base"_overleaf.zip && zip -qr "../${base}_overleaf.zip" .)
}
build chicago/paper_values_euromaidan_en_v7_chicago.md chicago/references.bib chicago paper_values_euromaidan_en_v7_chicago
build chicago/anon/paper_values_euromaidan_en_v7_chicago_anon.md chicago/anon/references_anon.bib chicago/anon paper_values_euromaidan_en_v7_chicago_anon
echo built
