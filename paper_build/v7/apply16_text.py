"""Last step of the v7 text build: numbers in the prose that follow the rule of at least 16 valid answers.
Input: scratch16/paper_tables16.md (v7 text with the table rows rebuilt by regen_tables_16.py --apply).
Output: paper/paper_values_euromaidan_en_v7.md. Every replacement must match exactly once (or the stated count)."""
s = open('scratch16/paper_tables16.md', encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a)
    s = s.replace(a, b)
# sample sizes and the rule
rep("n = 1 641, 1 386 and 2 576 respondents with at least 17 valid items", "n = 1 668, 1 394 and 2 596 respondents with at least 16 valid items")
rep("(n = 1 641, 1 386 and 2 576)", "(n = 1 668, 1 394 and 2 596)")
rep("(person-centred scores; n = 1640, 1386, 2575)", "(person-centred scores; n up to 1668, 1394 and 2596)")
rep("(n = 1641 in 2013 and 1386 in 2022 on the common territory)", "(n = 1668 in 2013 and 1394 in 2022 on the common territory)")
assert '17 valid' not in s
# Table 3 in the text
rep("(4.71 in 2013, 4.94 in January 2022 and 4.91 in 2024)", "(4.72 in 2013, 4.93 in January 2022 and 4.91 in 2024)")
rep("Hedonism (+0.27 points, +7.5 per cent)", "Hedonism (+0.26 points, +7.5 per cent)")
rep("self-direction (+0.24, +5.9 per cent)", "self-direction (+0.25, +5.9 per cent)")
rep("security (+0.22, +4.7 per cent)", "security (+0.22, +4.6 per cent)")
rep("rose by 0.20 and 0.21, and conservation", "each rose by 0.20, and conservation")
rep("(+0.08 points on average, p = 0.010)", "(+0.08 points on average, p = 0.009)")
# regions
rep("(+0.25 and +0.19 points)", "(+0.25 and +0.18 points)")
rep("by 0.33 points in the West, 0.36 in the Centre, 0.54 in the South and 0.20 in the East", "by 0.34 points in the West, 0.36 in the Centre, 0.55 in the South and 0.20 in the East")
# displaced respondents, territory
rep("(147 of them answered the questions on values in 2024)", "(148 of them answered the questions on values in 2024)")
rep("by no more than 0.028 SD", "by no more than 0.029 SD")
rep("in any indicator (Figure 5)", "in any indicator (Figure 9)")
# Appendix B
rep("occupation and work +0.02 (+0.00 to +0.04); language and religion +0.02 (−0.05 to +0.10)", "occupation and work +0.02 (+0.00 to +0.05); language and religion +0.02 (−0.06 to +0.09)")
rep("and within groups alike on all four blocks +0.46 (95 per cent)", "and within groups alike on all four blocks +0.46 (96 per cent)")
# author's decisions of 6 December: one-sentence ethics statement; funder of the 2022 study as in the Data section; no DOI placeholder
rep("This study is a secondary analysis of anonymised survey data. The data were collected by the survey organisations, which obtained respondents' informed consent; the author had no access to information that could identify respondents. Under [AUTHOR: name the rule or body, e.g. the KSE research ethics policy], secondary analysis of anonymised survey data does not require ethics approval. [AUTHOR: confirm this statement.]",
    "This study is a secondary analysis of anonymised, publicly available data of the European Social Survey.")
rep("was funded by [AUTHOR: name the funder of the 2022 related study]", "was funded by the International Renaissance Foundation and the Embassy of Sweden in Ukraine")
rep(" [AUTHOR: add the dataset editions and DOIs]", "")
assert '[AUTHOR' not in s
open('paper/paper_values_euromaidan_en_v7.md', 'w', encoding='utf-8').write(s)
print('16-rule text written')
