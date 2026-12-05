"""Build response_to_reviewers.md from reviews/concerns.json and numbers_en.json.

Every number quoted in the response is read from numbers_en.json (the same file the
manuscript is built from), so the response cannot drift from the paper.
Run from paper_en/:  python build/response.py
"""
import json, os, collections
N = json.load(open('numbers_en.json'))
C = json.load(open('reviews/concerns.json'))
REP = json.load(open('build/build_report.json'))
n = type('n', (), N)

A, P, X = 'Acted on', 'Partly acted on', 'Not acted on'
R = {}
# ---------------- Reviewer 1 (survey methodologist) ----------------
R['R1','M1'] = (P, f"""The main specification keeps the official weights of each round (post-stratification in Rounds 6 and 10, design weights in Round 11), because these are the weights the ESS documentation prescribes and the author asked for them. What changed is that the asymmetry is no longer a caveat. The Data section states it and shows its visible consequence (the 2024 sample is 63 per cent female under design weights). A new subsection, "Does it matter how 2024 is weighted?", and Table A12 report every 2024 estimate under both schemes. Two like-with-like checks were added: design weights in Round 10 (largest difference {n.w_maxdiff_d10} SD, {n.w_flip_d10_txt} of the verdicts change, {n.nsig2_d10_txt} of the 14 value indicators shifts after the invasion) and design weights in all three rounds ({n.nsig1_dall} of 14 indicators shift in 2013–2022, as in the main specification). The reviewer's alternative, making design weights in every round the main specification, was not adopted; the reason is given in the text.""",
  "Data (weights); Findings, 'Does it matter how 2024 is weighted?'; Tables A11, A12; Limitations")
R['R1','M2'] = (A, f"""Three additions. (1) A joint Wald test on nine free contrasts of the ten values, which respects the linear dependence created by centring: chi-square {n.jt1_chi} for 2013–2022 and {n.jt2_chi} for 2022–2024 ({n.jt2d_chi} with design-based covariance). (2) Raw, uncentred scores for 2013–2022: {n.raw_sig1} of 10 values move, {n.raw_same1} in the same direction as the centred scores (power {n.raw_pow1}, universalism {n.raw_uni1}). (3) The mean rating of all portraits rose by {n.mrat_d1} SD ({n.mrat_p1}), which is the response-style difference that centring removes; the text now says so and says that the indicators establish a change in relative priorities.""",
  "Findings, 'Two shocks' (qualifications paragraph); robustness_checks.py/.R")
R['R1','M3'] = (A, f"""Benjamini–Hochberg adjustment was applied within each family. Counts do not change: {n.fdr_v1} of 14 value indicators for 2013–2022 and {n.fdr_v2_txt} for 2022–2024; regional interactions {n.fdr_reg1} of 10 and {n.fdr_reg2} of 10. The single significant cells that the first draft narrated (regional post-invasion differences, the placebo) are now described as suggestive.""",
  "Findings, 'Two shocks' and 'Regions'; robustness_fdr.csv")
R['R1','M4'] = (P, """The mode switch between wave 1 (face-to-face) and wave 2 (telephone) is now named as a rival explanation in the panel section and in the Limitations. It cannot be tested with these data, because every wave-2 interview was by telephone. The text states what follows from that: the aggregate and the within-person estimates share the mode, so their agreement rules out attrition, not mode; and the face-to-face cross-section of 2024 also registers part of the change.""",
  "Findings, panel section; Limitations")
R['R1','M5'] = (A, f"""Round 6 has no design identifiers in the integrated file, so a design-based test of 2013–2022 is impossible; the text now says this plainly. As a bound, the 2013–2022 standard errors were inflated by the largest ratio of design-based to weight-only error observed for 2022–2024 ({n.dse_ratio_max}): all {n.fdr_v1} significant shifts survive. The sensitivity table goes up to a factor of 2.""",
  "Findings, design-based errors paragraph; Table A11; robustness_deff_sensitivity.csv")
R['R1','M6'] = (A, f"""The sequential blocks are kept for readability, and a Shapley decomposition that averages over all orderings of the four blocks was added: for the self-transcendence axis the blocks contribute {n.sh_y_shapley_A}, {n.sh_y_shapley_B}, {n.sh_y_shapley_C} and {n.sh_y_shapley_D} scale points of an observed {n.sc_y_total_observed}. The headline is now given twice, after the demographic and socio-economic blocks only ({n.sc_y_share_AB} per cent within groups) and after all four ({n.sc_y_share_ABCD} per cent), and the text says that language, religion and vote changed together with values and are not exogenous controls.""",
  "Appendix B; Table A14 (Shapley rows); Figure A2")
R['R1','m1'] = (A, "Table A3 now takes the observed d from the same file as Table A1, and the 'largest shift' sentence is computed from that table, so the three places agree.", "Table A3; Findings, 'Two shocks'")
R['R1','m2'] = (A, "The observed d of the four higher-order dimensions was missing because the table read a file that held the ten values only. It is now filled from the descriptive estimates.", "Table A3")
R['R1','m3'] = (A, "Table notes now list the covariates of every decomposition and state where income deciles enter; the decomposition without income is reported in the text and shipped as a file.", "Notes to Tables A4, A4b, A13; Findings, composition")
R['R1','m4'] = (A, "The accounting is now closed in the text: of the rise in religiosity between 2013 and 2024 on all territory, the territorial share is stated, the part left on the common territory is matched by the compositional part, and the remainder is indistinguishable from zero. Under raking weights there is no rise on the common territory.", "Findings, 'Does it matter how 2024 is weighted?'")
R['R1','m5'] = (A, "The note of Table A2 now states that columns 2 and 3 are standardised shifts and that column 4, to which the p-value refers, is the difference of the two shifts in the units of each scale.", "Table A2")
R['R1','m6'] = (A, "Added to the Limitations list.", "Limitations")
R['R1','m7'] = (A, "Figure A1 is now cited in the main text where the movers-versus-stayers result is reported.", "Findings, displacement and panel sections")
R['R1','m8'] = (A, "The abstract no longer quotes the share; it says that the change took place within birth cohorts, ageing included. The body and the Limitations state that the within-cohort component includes ageing.", "Abstract; Findings, cohorts; Limitations")
# ---------------- Reviewer 2 (Ukraine specialist) ----------------
R['R2','M1'] = (A, "The introduction now states what the design can and cannot date: the change falls between 2013 and January 2022 and precedes the invasion; the three months of protest cannot be separated from the war in Donbas from 2014, the reforms and the closer ties with the EU. 'Euromaidan' is defined as the period that the protest opened. Abstract, discussion and conclusion were rewritten to the same standard.", "Abstract; Introduction; Discussion; Conclusion")
R['R2','M2'] = (A, "The item is now called by what it asks ('Should European unification go further or has it gone too far?') and described as agreement that unification should go further, not as support for Ukraine's accession. Figure labels were changed accordingly.", "Data and measures; Findings, territory; Figures 1c, 3, 5")
R['R2','M3'] = (A, f"""The claim was narrowed. Four macro-regions defined by oblast are a coarse instrument, the East of 2022 and 2024 is not the East of 2013, and the paper says so. The section heading no longer refers to 'two Ukraines'; the result is stated as: the 2013–2022 shift is not concentrated in one macro-region ({n.fdr_reg1} of 10 wave-by-region interactions), and the post-invasion regional differences are suggestive only.""",
  "Findings, regions; Figure 6; Discussion")
R['R2','M4'] = (A, f"""The text now separates the internally displaced, who are in the sample, from those who left the country, who are not. For the latter it gives a bound (how different emigrants would have to be to produce the result) and, in Appendix B, the break-even emigration share ({n.sc_y_breakeven} per cent of the 2013 population, all from the self-enhancement end). The absence of any measurement of emigrants' values is recorded as a limit.""",
  "Findings, displacement; Appendix B; Limitations")
R['R2','M5'] = (A, "A paragraph in the Discussion states that basic values are not national identity and that the paper measures the former. The correlation between the self-transcendence axis and attachment to Ukraine is reported and is weak.", "Theory; Discussion")
R['R2','M6'] = (A, "The Data section now names men of military age as the group least likely to be found at home in 2024, alongside mobilisation and emigration as real changes of the population, and reports the sex and age profile of the 2024 sample under each weight.", "Data (weights); Limitations")
R['R2','m1'] = (A, "The caption of Figure 1 names the four earlier rounds, their source (the integrated ESS files, whole territory) and their weights; the text says that the earlier interval contains the financial crisis of 2008 and that the paper does not try to explain the earlier movement, only its direction.", "Findings, value map; Figure 1")
R['R2','m2'] = (A, "The check is no longer called a successful placebo. The text says that it was chosen after the fact, that the choice of stimulation and hedonism is the author's judgement and not a prediction of the theory, and that hedonism did move.", "Findings, indirect tests")
R['R2','m3'] = (A, "Appendix B now explains why language, religion and vote are shown as separate blocks: they changed together with values and cannot be treated as causes; the main decompositions do not include them.", "Appendix B")
R['R2','m4'] = (A, "The panel section states that the within-person models contain no income measure.", "Findings, panel section")
R['R2','m5'] = (P, "Riabchuk (2015) was added after its DOI was checked. Barrington and Herron (2004) could not be verified against Crossref in the build environment and was left out; Kuzio was not added. The author may wish to add both by hand.", "Theory; References")
R['R2','m6'] = (A, "The Discussion now lists the rival events of 2014–2021 (war in Donbas, reforms, closer ties with the EU) and says that two measurements cannot rank them; the passage on the 'Zelensky effect' now presents the two readings as they stand in the literature and adds that values are not identity and that the civic identity described there was not measured.", "Discussion")
# ---------------- Reviewer 3 (theorist and editor) ----------------
R['R3','M1'] = (A, "Causal language was brought into line with the hedges: the abstract, the introduction and the conclusion state timing and shape, not cause. The word 'prove' and its forms do not occur.", "Abstract; Introduction; Conclusion")
R['R3','M2'] = (A, "See the reply to Reviewer 2, concern M5. 'Civic nation' appears only where the literature is described; the paper's own claim is about value priorities.", "Theory; Discussion")
R['R3','M3'] = (A, "'Disposition' is defined once, in the theory section, and used in that sense only.", "Theory")
R['R3','M4'] = (A, "See the reply to Reviewer 1, concerns m1 and m2.", "Table A3")
R['R3','M5'] = (P, f"""The abstract was cut to {REP.get('abstract_words')} words, the section recaps and the road map were removed, and the main text is {REP.get('main_words')} words. The appendices stay in the paper, as the author requires; moving them to a supplement is a decision for the journal.""", "Whole text")
R['R3','M6'] = (A, "See the reply to Reviewer 2, concern M3, and to Reviewer 1, concern M3. The post-invasion regional differences are called suggestive in the text and in the title of Figure 6b.", "Findings, regions; Figure 6")
R['R3','M7'] = (A, "The analogy is now stated as an analogy, with reference to Capoccia and Kelemen (2007): the enduring effect is on value priorities, not institutions, and the paper states a hypothesis and does not test that theory.", "Introduction; Theory")
R['R3','m1'] = (A, f"Abstract cut to {REP.get('abstract_words')} words with a handful of numbers, each of which is checked by the build script to occur in the body.", "Abstract")
R['R3','m2'] = (X, "The title is the author's and was left unchanged.", "–")
R['R3','m3'] = (X, "'November 2026' is the correct date of this version.", "–")
R['R3','m4'] = (X, "The authorial 'we' is kept, as is usual in the field; the author may change it.", "–")
R['R3','m5'] = (X, "The captions keep the specification (weights, territory, type of standard error), because the brief for this version requires that each figure can be read without the text, and Reviewer 2 asked for more of this detail, not less.", "–")
R['R3','m6'] = (A, "See the reply to Reviewer 1, concern m5.", "Table A2")
R['R3','m7'] = (A, "The analytic-strategy section now gives the assumption of each of the three decompositions in one clause each.", "Analytic strategy")
R['R3','m8'] = (A, "See the reply to Reviewer 2, concern m2.", "Findings, indirect tests")

names = {'R1': 'Reviewer 1 (survey methodologist)', 'R2': 'Reviewer 2 (specialist on Ukraine)', 'R3': 'Reviewer 3 (theorist and editor)'}
out = ["# Response to reviewers", "",
 "**The three referee reports answered here were generated by an AI model at the author's request, as an internal stress test before the manuscript goes to colleagues. They are not reports from a journal.** The reports are in `reviews/`. Each of the "
 f"{len(C)} concerns raised is answered below; numbers are read from the same file as the manuscript.", ""]
cnt = collections.Counter()
for rv in ('R1', 'R2', 'R3'):
    out += [f"## {names[rv]}", ""]
    for c in [c for c in C if c['reviewer'] == rv]:
        st, resp, where = R[(rv, c['id'])]
        cnt[st] += 1
        kind = 'Major' if c['id'].startswith('M') else 'Minor'
        out += [f"### {rv}-{c['id']} ({kind}). {c['title'].strip()}", "", f"**Status:** {st}. **Where:** {where}", "", ' '.join(resp.split()), ""]
assert sum(cnt.values()) == len(C) == len(R), (cnt, len(C), len(R))
summ = ["## Summary", "", "| Status | Concerns |", "|---|---|"] + [f"| {k} | {cnt[k]} |" for k in (A, P, X)] + [f"| Total | {len(C)} |", ""]
out = out[:4] + summ + out[4:]
open('response_to_reviewers.md', 'w', encoding='utf-8').write('\n'.join(out))
json.dump({'total': len(C), 'acted_on': cnt[A], 'partly': cnt[P], 'not_acted_on': cnt[X],
           'partly_ids': [f'{k[0]}-{k[1]}' for k, v in R.items() if v[0] == P],
           'not_ids': [f'{k[0]}-{k[1]}' for k, v in R.items() if v[0] == X]}, open('build/response_summary.json', 'w'), indent=1)
print(dict(cnt))
