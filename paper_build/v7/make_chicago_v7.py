"""Chicago author-date version of the v7 paper: in-text citations become pandoc citation keys of chicago/references.bib.
Writes chicago/paper_values_euromaidan_en_v7_chicago.md. Run from working_v7/: python3 code/make_chicago_v7.py"""
import re, json
K = json.load(open('chicago/keys.json'))
s = open('paper/paper_values_euromaidan_en_v7.md', encoding='utf8').read()
def surnames(auth):
    a = auth.replace(', &', ',').replace(' & ', ', ')
    parts = [p.strip() for p in a.split(',')]
    if not re.search(r', [A-Z]\.', auth): return [auth.rstrip('.')]
    return [parts[i].split(' (')[0] for i in range(0, len(parts), 2)]
LAB = {}
for k, v in K.items():
    n = surnames(v['auth']); y = v['year']
    labs = []
    if len(n) == 1: labs.append(n[0])
    elif len(n) == 2: labs.append(f'{n[0]} and {n[1]}')
    else: labs += [', '.join(n[:-1]) + ' and ' + n[-1], f'{n[0]} et al.']
    if 'European Social Survey' in n[0]: labs.append('ESS ERIC')
    for l in labs: LAB[f'{l} {y}'] = k
LAB['Onuch and Hale 2022'] = 'onuch2022'
ref_i, app_i = s.index('## References'), s.index('## Appendix A')
head, refs, tail = s[:ref_i], s[ref_i:app_i], s[app_i:]
used = set()
def one(part):
    """'prefix Label Year[, Figure 2]' -> 'prefix @key[, Figure 2]' or None."""
    part = part.strip()
    m = re.match(r'^(.*?)(\d{4}[ab]?)(, (?:Figure|p\.|pp\.) .+)?$', part)
    if not m: return None
    before, y, loc = m.groups()
    for L in sorted(LAB, key=len, reverse=True):
        nm, yr = L.rsplit(' ', 1)
        if yr == y and before.rstrip().endswith(nm):
            pre = before.rstrip()[:-len(nm)]
            if re.search(r'\d{4}', pre): return None
            k = LAB[L]; used.add(k)
            return f'{pre}@{k}' + (loc or '')
    return None
def cite_group(inner):
    out = []
    for part in re.split(r';\s*', inner):
        r = one(part)
        if r is None:
            subs = [one(x) for x in re.split(r',\s*(?:and\s+)?', part)]
            if not subs or None in subs: return None
            r = '; '.join(subs)
        out.append(r)
    return '; '.join(out)
def par(m):
    r = cite_group(m.group(1))
    return f'[{r}]' if r else m.group(0)
def conv(t):
    t = re.sub(r'\(([^()]*\b(?:19|20)\d\d[ab]?[^()]*)\)', par, t)
    def nar(m):
        lab = f'{m.group(1)} {m.group(2)}'
        if lab not in LAB: return m.group(0)
        k = LAB[lab]; used.add(k)
        return f'@{k}' + (f' [{m.group(3)}]' if m.group(3) else '')
    t = re.sub(r"((?:[A-Z][\w’'-]+(?:, | and |\s)?){1,4}?)\s?\((\d{4}[ab]?)(?:, ([^)]+))?\)", lambda m: nar2(m), t)
    return t
def nar2(m):
    name = m.group(1).strip(); y = m.group(2)
    for L in sorted(LAB, key=len, reverse=True):
        nm, yr = L.rsplit(' ', 1)
        if yr == y and name.endswith(nm):
            k = LAB[L]; used.add(k); pre = name[:-len(nm)]
            return f'{pre}@{k}' + (f' [{m.group(3)}]' if m.group(3) else '')
    return m.group(0)
head, tail = conv(head), conv(tail)
new_refs = '## References\n\n::: {#refs}\n:::\n\n'
out = head + new_refs + tail
open('chicago/paper_values_euromaidan_en_v7_chicago.md', 'w', encoding='utf8').write(out)
left = re.findall(r'\([^()]*\b(?:19[5-9]\d|20[0-2]\d)[ab]?\)', head + tail)
print('cited keys:', len(used), '| not cited in text:', sorted(set(K) - used))
print('parentheses with years left unconverted (check):'); [print('  ', x) for x in sorted(set(left))]
