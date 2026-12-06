"""Anonymised copy of the Chicago version for double-anonymous review.
Removes the author's name, affiliation and e-mail, the links to the author's code repository and to the
institutional data repository. The author's own publications stay cited in the normal third-person way.
Writes chicago/anon/paper_..._anon.md and chicago/anon/references_anon.bib.
Run from working_v7/: python3 code/make_anon_v7.py"""
import re, os
os.makedirs('chicago/anon', exist_ok=True)
src = open('chicago/paper_values_euromaidan_en_v7_chicago.md', encoding='utf8').read()
bib = open('chicago/references.bib', encoding='utf8').read()
SELF = {}   # the author's own publications stay cited in the normal way (author's decision, 6 Dec 2026)
s = src
s = re.sub(r'\nTymofii Brik, Kyiv School of Economics, Kyiv, Ukraine\n', '\n', s)
s = re.sub(r'\nCorresponding author: [^\n]*\n', '\n', s)
s = s.replace(' are available at https://github.com/KSE-Sociological-Center/ESS10_Ukraine.', ' are available from the national team [link removed for anonymised review].')
s = s.replace(', e.g. the KSE research ethics policy]', ']')
s = s.replace('https://github.com/tymofiibrik/euromaidan-values-replication', '[repository link removed for anonymised review]')
for k, a in SELF.items(): s = re.sub(rf'@{k}\b', f'@{a}', s)
for bad in ['Tymofii', 'tbrik', 'kse.org', 'Kyiv School', 'tymofiibrik', 'KSE']:
    assert bad not in s, bad
open('chicago/anon/paper_values_euromaidan_en_v7_chicago_anon.md', 'w', encoding='utf8').write(s)
entries = re.split(r'\n(?=@)', bib.strip())
keep = [e for e in entries if re.match(r'@\w+\{(\w[\w-]*),', e).group(1) not in SELF]
for k, a in sorted(SELF.items(), key=lambda x: x[1]):
    y = re.search(r'\d{4}', a).group(0)
    keep.append(f'@misc{{{a},\n  author = {{{{Author}}}},\n  date = {{{y}}},\n  title = {{Details removed for anonymised review}}\n}}')
b = '\n\n'.join(keep) + '\n'
open('chicago/anon/references_anon.bib', 'w', encoding='utf8').write(b)
print('anonymised; bib entries', len(keep))
