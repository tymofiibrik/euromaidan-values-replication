# One R file for "Value Shift in Time of Revolution and War: Ukraine, 2013-2024" (working version 5)

`values_paper.R` (652 lines) reproduces every table and figure of the main text and the numbers quoted around them.
It uses only the tidyverse. No functions are defined in the file.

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
| 4b Map of December 2013 | Figure 2; sentence on the populations nearest to the protesters | `figure_2_euromaidan_map_december_2013.png`, `figure_2_distance_to_protesters.csv` |
| 5 Value map | Figure 3; sentence on the share of power in the move to the right | `figure_3_value_map.png`, `figure_3_value_map_coordinates.csv` |
| 6 Ratings 2005-2013 | Table 1 | `table_1.csv` |
| 7 Ratings 2013, 2022, 2024 | Table 2; Table 3 (H1); sentence on answers to all 21 portraits | `table_2.csv` |
| 7.4 Order of the ten values | Figure 1; the puzzle in the Introduction; section "Which values matter most" | `figure_1_value_ratings.png`, `.csv` |
| 8 Composition of the sample | Figure 4; Table 3 (H2) | `figure_4_composition.csv`, `.png` |
| 9 Birth cohorts | Figure 5; sentence on the number of cohorts | `figure_5_cohort_means.csv`, `figure_5_cohorts.png`, `text_cohort_changes.csv` |
| 10 Macro-regions | Figure 6 | `figure_6_regions.csv`, `.png` |

Figure 1 is drawn in part 7.4, after Table 2, because it uses the numbers of Table 2. Figure 2 is not estimated from survey data here: its points were read from the figure published by Sviatnenko and Vinogradov (2014) and are in `data/euromaidan_value_map_december_2013.csv`.

`results/console_output.txt` is what the file printed on 29 November 2026.

## Check against the manuscript
The tables the manuscript was built from (Python, `analysis/output/main_text/` of the replication package) were compared with the output of this file (`results/comparison_with_manuscript_tables.csv`):

| Result | Values compared | Largest difference |
|---|---|---|
| Table 1 | 10 | 1.8e-15 |
| Table 2 | 14 | 2.7e-15 |
| Figure 1: mean ratings in the three rounds | 30 | 8.9e-16 |
| Figure 2: positions read from the published map (same file as the manuscript figure) | 38 | 0 |
| Figure 3: coordinates of 279 country-rounds | 558 | 5e-16 |
| Figure 4: total change and composition part | 14 | 1.8e-15 |
| Figure 4: bootstrap limits (R draws its own samples) | 14 | 0.0077 |
| Figure 5: cohort means | 60 | 1.8e-15 |
| Figure 6: regional change in priority | 56 | 2.2e-16 |

The bootstrap limits of Figure 4 use R's own random draws and therefore differ from the published ones in the third decimal.

## Changes from the file for working version 4
- New Figure 1 (order of the ten values in the three rounds) and new Figure 2 (map of December 2013); the former Figures 1 to 4 are now Figures 3 to 6, and the output files were renamed accordingly.
- A fourth data file, `data/euromaidan_value_map_december_2013.csv`, described in `data/data_dictionary.csv`.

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
