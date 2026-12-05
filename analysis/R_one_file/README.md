# One R file for "Less Power, More Openness: Values Shift in Ukraine" (working version 7, 5 December 2026)

`values_paper.R` builds the Ukrainian data set from the ESS files and reproduces the main tables and figures of the earlier versions of the paper.
It uses only the tidyverse and haven, and no functions of its own. It runs on R 4.0 and later: the pipe is `%>%`, not `|>`.

## Data to download (folder `raw/`, next to the R file)
- `ESS6UA.sav`: ESS Round 6, Ukraine, July–August 2013, edition 2.1 (ess.sikt.no)
- `ESS10UAe3_0.sav`: ESS Round 10 related study, Ukraine, January–February 2022 (ess.sikt.no; latest edition at github.com/KSE-Sociological-Center/ESS10_Ukraine)
- `ESS11e04_2.sav`: ESS Round 11 integrated file, edition 4.2. Only Ukraine (May–July 2024) is used; it carries the answers and the official weights

Part 1.1 of the script reads these three files and writes `data/ess_ukraine_2013_2022_2024.csv`. Check on 5 December 2026: the rebuilt file matches the earlier file in every cell, with one exception, and the script's output is identical.
- The earlier file took the 2024 answers from the national file and only the weights from the integrated file. In the integrated file the answers are the same, but `idno` is numbered differently.
- One 2024 respondent's year of birth is 1934 in the integrated file and 1929 in the national file.
- The 2005–2011 file (`data/ess_ukraine_2005_2011.csv`) is an extract of the 21 portraits and `pspwght` for Ukraine from the integrated files of Rounds 2–5. The country means (`data/value_map_country_means.csv`) are country-round averages.

## How to run
1. Open `values_paper.R` in RStudio.
2. Session > Set Working Directory > To Source File Location.
3. Run the file from top to bottom (Source, or line by line). It takes about half a minute.
Package: `install.packages("tidyverse")`.

## What is where in the file
| Part of the file | Place in the paper | Output in `results/` |
|---|---|---|
| 0 Packages, 1 Data | | |
| 2 The 21 portraits, ten values, four groups | Section "Measuring values" | |
| 3 Ratings and priorities | Section "Measuring values" | |
| 4 Sample sizes, education, age | Section "Data"; first paragraph of "What is the driver of change?" | console |
| 5 Value map | Figure 1; sentence on the share of power in the move to the right | `figure_1_value_map.png`, `figure_1_value_map_coordinates.csv` |
| 6 Ratings 2005-2013 | Table 1 | `table_1.csv` |
| 7 Ratings 2013, 2022, 2024 | Table 2; Table 3 (H1); sentence on answers to all 21 portraits | `table_2.csv` |
| 8 Composition of the sample | Figure 2; Table 3 (H2) | `figure_2_composition.csv`, `.png` |
| 9 Birth cohorts | Figure 3; sentence on the number of cohorts | `figure_3_cohort_means.csv`, `figure_3_cohorts.png`, `text_cohort_changes.csv` |
| 10 Macro-regions | Figure 4 | `figure_4_regions.csv`, `.png` |

`results/console_output.txt` is what the file printed on 29 November 2026.

## Check against the manuscript
The tables the manuscript was built from (Python, `analysis/output/main_text/` of the replication package) were compared with the output of this file:

| Result | Values compared | Largest difference |
|---|---|---|
| Table 1 | 10 | 3.1e-14 |
| Table 2 | 14 | 3.2e-14 |
| Figure 2: total change and composition part | 14 | 1.8e-15 |
| Figure 2: bootstrap limits (R draws its own samples) | 14 | 0.0077 |
| Figure 3: cohort means | 60 | 1.8e-15 |
| Figure 4: regional change in priority | 56 | 2.2e-16 |
| Figure 1: coordinates of 279 country-rounds | 558 | 5e-16 |
| Text: change in the mean rating of all portraits (2 changes, 2 p-values) | 4 | 1.4e-05 |

The bootstrap limits of Figure 2 use R's own random draws and therefore differ from the published ones in the third decimal.

## Changes from the file for working version 3
- The former Figure 2 (change in ratings with intervals) was removed from the paper and from this file; Figures 3 to 5 are now Figures 2 to 4.
- The cohort decomposition and the joint test of equal change across macro-regions are no longer quoted in the paper and were removed; `sandwich` and `lmtest` are no longer needed.
- The test of the change in the mean rating of all 21 portraits is now computed on the respondents of Table 2 in the paper as well (2013 to January 2022: +0.08, p = 0.010). The paragraph that quoted the change from January 2022 to 2024 was deleted from the paper; this file still prints it (-0.05, p = 0.035; version 3 had reported p = 0.06 from a wider sample).

## Data (`data/`)
- `ess_ukraine_2013_2022_2024.csv` (6,370 respondents): ESS round 6 (July-August 2013; country file ESS6UA, edition 2.1), round 10 (January-February 2022; file ESS10UAe3_0.sav of the national team, github.com/KSE-Sociological-Center/ESS10_Ukraine) and round 11 (May-July 2024; answers from the national file, weights from the integrated ESS file, edition 4.2).
- `ess_ukraine_2005_2011.csv` (7,809 respondents): ESS rounds 2 to 5, Ukraine, from the integrated ESS files (ess.sikt.no).
- `value_map_country_means.csv` (279 country-rounds): mean ratings of the ten values in every ESS country and round, computed from the integrated ESS files by `value_map_ca.py` of the replication package.
- `data_dictionary.csv`: every column.
The three files were written by `make_r_data.py` from the files of the replication package: columns are selected, renamed and labelled in English; nothing is recomputed.

## Differences from the published figures
- Figure 1 is drawn without the bootstrap bars around Ukraine's positions (they need the raw ESS files of all countries).
- The figures are plain ggplot2 versions of the figures in the paper (same numbers, simpler layout).
- Appendix tables are not covered; they are produced by the scripts of the replication package.
