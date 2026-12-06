#!/usr/bin/env bash
# Anonymised copy of the R replication script and its README (no author name, no institutional or personal links).
# Run from working_v7/. Data files are not copied (respondent data are never shared; reviewers download them from the ESS).
set -euo pipefail
O=chicago/anon/R_code; rm -rf "$O"; mkdir -p "$O"
sed -e 's/^# Tymofii Brik, Kyiv School of Economics\. /# /' \
    -e 's#(also at github.com/KSE-Sociological-Center/ESS10_Ukraine)#(latest edition also from the national team; link removed for anonymised review)#' \
    R_one_file/values_paper.R > "$O/values_paper.R"
sed -e 's#latest edition at github.com/KSE-Sociological-Center/ESS10_Ukraine#latest edition also from the national team; link removed for anonymised review#g' \
    -e 's#github.com/KSE-Sociological-Center/ESS10_Ukraine#[link removed for anonymised review]#g' \
    R_one_file/README.md > "$O/README.md"
! grep -n -i "brik\|kse\|tymofii\|kyiv school\|github.com/tymofiibrik" "$O"/* || { echo "identifying text left"; exit 1; }
echo "anonymised R code in $O"
