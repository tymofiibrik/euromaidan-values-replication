"""Submission package for Problems of Post-Communism (order asked by the guest editors, e-mail of 11 Oct 2024):
title page; abstract; keywords; main text; declarations; references; appendices; tables on individual pages; figures; figure captions as a list.
Input: the Chicago author-date versions built by build_chicago_v7.sh. Output: submission/ (anonymised manuscript md, title page md, figure files)."""
import re, os, shutil
ANON = 'chicago/anon/paper_values_euromaidan_en_v7_chicago_anon.md'
NAMED = 'chicago/paper_values_euromaidan_en_v7_chicago.md'
OUT = 'submission'; os.makedirs(OUT + '/figures', exist_ok=True)
PB = '\n```{=openxml}\n<w:p><w:r><w:br w:type="page"/></w:r></w:p>\n```\n'

def fill(s):
    assert '[AUTHOR' not in s   # placeholders are settled in apply16_text.py
    return s

left = []
for SRC, NAME in ((NAMED, 'manuscript'), (ANON, 'manuscript_anonymous')):   # the journal reviews single-anonymous: the named file is the one to submit
    tables, figs = [], []
    s = fill(open(SRC, encoding='utf-8').read())
    L = s.split('\n')
    iA = L.index('## Appendix A: Full Tables')
    head, app = L[:iA], L[iA:]
    def strip(lines, take_tables):
        out, i = [], 0
        while i < len(lines):
            l = lines[i]
            m = re.match(r'!\[(Figure [A-Z]?\d+)\]\((figures/[^)]+)\)', l)
            if m:
                j = i + 1
                while not lines[j].strip(): j += 1
                assert lines[j].startswith('*' + m.group(1) + '.'), lines[j][:60]
                figs.append((m.group(1), m.group(2), lines[j].strip('*')))
                out.append(f'[{m.group(1)} near here]'); i = j + 1; continue
            m = re.match(r'\*\*(Table [A-Z]?\d+b?)\.', l)
            if m and take_tables:
                j = i + 1; blk = [l]
                while j < len(lines) and (not lines[j].strip() or lines[j].startswith('|')): blk.append(lines[j]); j += 1
                if j < len(lines) and lines[j].startswith('*') and not lines[j].startswith('**'): blk.append(lines[j]); j += 1
                assert any(b.startswith('|') for b in blk), l[:50]
                tables.append((m.group(1), blk)); out.append(f'[{m.group(1)} near here]'); i = j; continue
            out.append(l); i += 1
        return out
    head = strip(head, True); app = strip(app, False)
    doc = head + app + ['', '## Tables', '']
    for k, (lab, blk) in enumerate(tables):
        doc += ([PB] if k else []) + blk + ['']
    doc += [PB, '## Figures', '']
    for k, (lab, f, cap) in enumerate(figs):
        doc += ([PB] if k else []) + [f'![]({f})', '', lab, '']
        shutil.copy('paper/' + f, f"{OUT}/figures/{lab.replace(' ', '_')}.png")
    doc += [PB, '## Figure captions', ''] + [c + '\n' for _, _, c in figs]
    t = '\n'.join(doc)
    left = re.findall(r'\[AUTHOR[^\]]*\]', t)   # the ethics sentence waits for the author's wording
    if NAME == 'manuscript_anonymous':
        for bad in ('Brik, Kyiv', 'tbrik', 'github.com', 'Kyiv School'): assert bad not in t, bad
    open(f'{OUT}/{NAME}.md', 'w', encoding='utf-8').write(t)

n = fill(open(NAMED, encoding='utf-8').read())
top = n[:n.index('## Abstract')]
def sec(name):
    a = n.index('## ' + name); b = n.index('\n## ', a + 5); return n[a:b].strip()
tp = top + '\n'.join(sec(x) + '\n' for x in ('Funding', 'Disclosure Statement', 'Declaration of Generative AI Use', 'Data Availability Statement'))
open(f'{OUT}/title_page.md', 'w', encoding='utf-8').write(tp)
print('tables', [a for a, _ in tables], '| figures', [a for a, _, _ in figs], '| placeholders left:', left)
