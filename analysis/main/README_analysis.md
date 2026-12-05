# Article A — analysis package (November 2026 revision)

Run everything from this folder (`article_A_values/analysis`); the order is in `../../run_all.sh` and in the top-level `README.md`.
The October 2026 README, in Ukrainian and describing the raking-weight version, is kept as `README_uk_2026-10.md`.

## Data (`data/`)

| File | Content |
|---|---|
| `values_harmonized_2013_2022_2024.csv` | ESS Ukraine rounds 6 (2013), 10 (January–February 2022) and 11 (2024), harmonised; one row per respondent; weights `w_official`, `w_rake11`, `w_design10`, `w_designall`; design identifiers `stratum`, `psu` (rounds 10 and 11); `common23` marks the 23 regions surveyed in all three rounds |
| `dictionary_values_harmonized.csv` | every variable: source, coding, note (English and Ukrainian) |
| `ess_r11_ukraine_official_weights.csv` | official Round 11 design weight, stratum and PSU from the integrated release ESS11 edition 4.2, linked one-to-one to the national file |
| `ess_r10_ukraine_design.csv` | stratum, PSU and design weight of Round 10 from the national release |
| `values_enriched_covariates.csv` | occupation, work, household, language, denomination and vote, for Appendix B |
| `ua_pvq_items_r2_r5.csv` | the 21 portrait items of Ukraine in rounds 2–5, for the value map |
| `liws_panel_harmonized.csv`, `liws_w1_with_ipw.csv` | LIWS panel (595 respondents) and wave 1 with inverse-probability weights for attrition |

## Weight schemes

`code/wscheme.py` reads the environment variable `WEIGHT_SCHEME` and sends results to a matching folder.

| Scheme | Round 6 | Round 10 | Round 11 | Output folder | Role |
|---|---|---|---|---|---|
| `official` (default) | post-stratification | post-stratification | official design weight | `output/` | main specification |
| `raking` | post-stratification | post-stratification | raking to the Round 10 structure | `output_raking/` | sensitivity (the October version) |
| `design10` | post-stratification | design weight | design weight | `output_design10/` | like-with-like for 2022→2024 |
| `designall` | design weight | design weight | design weight | `output_designall/` | like-with-like for all transitions |

## Code (`code/`)

| Script | What it does | R counterpart |
|---|---|---|
| `attach_official_weights_r11.py` | links the national Round 11 file to the integrated release and writes the official weights (raw data) | – |
| `00_attach_weights.py` | puts the four weight schemes and the design identifiers into the harmonised file | – |
| `wscheme.py`, `design_se.py` | weight switch; design-based variance of means and of differences (Taylor linearisation) | `design_se.R` |
| `descriptives.py` | weighted means, standardised shifts, sample composition, design-based errors of the 2022→2024 shifts | `design_se.R` |
| `displacement.py` | displaced against others, territorial sensitivity, bounds for the missing population, movers in the panel | `displacement.R` |
| `political_panel.py`, `political_panel_B.py`, `run_political_panel.py` | equality of the two period shifts, regions and their interaction tests, minimum detectable effects, values and attitudes, panel against cross-section, panel heterogeneity | `political_panel.R` |
| `composition.py`, `run_kob.py`, `run_kob_noinc.py`, `merge_kob_shards.py` | Kitagawa–Oaxaca–Blinder decomposition with bootstrap, with and without income | `composition.R` |
| `decomp_dfl_cohort.py` | DiNardo–Fortin–Lemieux reweighting and Firebaugh's cohort decomposition | `composition.R` |
| `build_inv_items.py`, `invariance.R`, `invariance_scores.R`, `collect_invariance.py` | multi-group confirmatory factor models (lavaan), partial scalar model, factor scores, weighted refit | (R only) |
| `kob_latent_sensitivity.py` | decomposition on factor scores and on raw scores | – |
| `prep_covariates.py` | covariates for Appendix B from the national files (raw data) | – |
| `sources_of_change.py` | sequential reweighting in four blocks, single-variable reweighting, cohort split, break-even emigration | `sources_of_change.R` |
| `sources_shapley.py` | Shapley values of the four blocks over all orderings | `sources_shapley.R` |
| `robustness_checks.py` | Benjamini–Hochberg counts, joint Wald tests, raw-score shifts, inflation of the 2013→2022 errors, value–attachment correlations | `robustness_checks.R` |
| `plain_shares.py` | shares of respondents that accompany the standardised shifts in the text | `plain_shares.R` |
| `value_map_coordinates.py`, `fig_value_map.py` | coordinates of every ESS country-round on the two value axes (raw data); Figure 1 | `value_map_ukraine.R` |
| `compare_weight_schemes.py` | `weights_official_vs_raking.csv`: every estimate under both schemes, with differences and verdicts | – |
| `r_python_compare.py` | `output/r_python_match.csv`: Python against R, block by block | – |
| `build_article_A.py`, `displacement_section.py` | builders of the Ukrainian manuscript, October 2026; **not runnable** from the package | – |

## Results

`output/` holds the main results; the three other output folders hold the same file names for the descriptive, displacement and panel stages (and, for `raking`, the decompositions). Files added in this revision: `design_se_shifts.csv`, `weights_meta.json`, `weights_official_vs_raking.csv`, `weights_comparison_summary.json`, `value_map_*.csv`, `plain_shares.csv`, `sources_of_change.csv`, `sources_shapley.csv`, `robustness_*.csv`, `invariance_weighted_fit.csv`, `latent_means_partial_weighted.csv`, `region_interaction_python_vs_R.csv`, `r_python_match*.csv`.

## Decisions that a reader of the code should know

- Value scores: 21 portrait items reversed (higher = more important) and centred on the respondent's own mean; missing if fewer than 17 items are valid (16 for the value map, to match the supplied cross-country table).
- Tables use weight-only standard errors (weighted standard deviation over the Kish effective sample size) for all three transitions, because Round 6 has no design identifiers. Design-based errors are reported for 2022→2024.
- Income deciles have different boundaries in each round and are not comparable; decompositions are reported with and without them.
- Bootstrap: respondents are resampled within round; strata and clusters are ignored. Seeds are fixed.
- In the single-variable reweighting of Appendix B, a missing value is a category of its own; no respondent is dropped (the script asserts this).
- The R package `survey` was not available; the design-based variance is coded by hand in both languages.
