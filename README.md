# Euromaidan and the values of ordinary Ukrainians, 2005–2024: replication code

Code for Tymofii Brik, "Euromaidan and value change in Ukraine" (manuscript submitted to *Problems of Post-Communism*, special issue on Euromaidan). Kyiv School of Economics.

**No respondent-level data are included.** The European Social Survey files are openly available after free registration and must be downloaded by the user (see below). `data_aggregate/` holds country-level means only.

## Data to download

| File | Source | Used for |
|---|---|---|
| ESS Rounds 2–5, Ukraine (integrated files) | ESS Data Portal, https://ess.sikt.no | 2005–2011 ratings |
| `ESS6UA.sav` (country file, Round 6, edition 2.1) | ESS Data Portal | 2013 |
| `ESS10UAe3_0.sav` (Round 10 related study for Ukraine, January–February 2022) | ESS Data Portal; latest edition (4.0) at https://github.com/KSE-Sociological-Center/ESS10_Ukraine, with methodology reports for Rounds 10 and 11 | January 2022 |
| `ESS_R11_Ukraine_MainQuest_final.sav` and ESS11 integrated file, edition 4.2 (design weights) | ESS Data Portal / Ukrainian ESS national team | 2024 |
| ESS Rounds 1–11, all countries (integrated files) | ESS Data Portal | country comparison |

## Layout

| Folder | What it does |
|---|---|
| `analysis/main/` | Python and R scripts for all estimates: weights, ratings and priorities, composition (Kitagawa–Oaxaca–Blinder), cohorts, regions, displacement, Appendix B reweighting, value maps, invariance, robustness. See `README_analysis.md` for one line on each script. |
| `analysis/R_one_file/` | `values_paper.R`: one tidyverse script reproducing the main tables and figures from the harmonised file; README describes the check against the Python results. |
| `paper_build/v4_build/`, `v6/`, `v7/` | Scripts that compute the numbers quoted in the text, draw the figures and build the manuscript (Markdown → Word). `v7/` holds the final version: country comparisons (`numbers_v7_perspective.py`, `numbers_v7_moves.py`, `numbers_v7_h4.py`) and Figures 2, 3, 4, 7, 10 and 11. |
| `data_aggregate/` | Country-round means of the 21 portraits, ten values and four groups (ESS Rounds 1–11), value-map coordinates, and the positions read from the published December 2013 map of Sviatnenko and Vinogradov (2014). |
| `latex/` | LaTeX source of the manuscript. |

Python: pandas, numpy, matplotlib, pyreadstat, statsmodels. R: tidyverse, survey.

Parts of the code were written with the help of a generative AI assistant (Claude, Anthropic); the author checked all analyses.

## Update of 6 December 2026: at least 16 valid answers everywhere

All results now use one rule: a respondent is scored if at least 16 of the 21 portrait items are answered (before, the three-round tables used 17). `analysis/main/rescore16.py` recomputes the person-centred scores under this rule and `analysis/main/run16.sh` reruns the analysis; `paper_build/v7/build_v7_all.sh` rebuilds the text, tables and LaTeX (`regen_tables_16.py` rebuilds every table from the outputs and checks that the earlier outputs reproduce the earlier tables). Group ratings are missing when one of the values of the group is missing. No respondent-level data are in this repository.
