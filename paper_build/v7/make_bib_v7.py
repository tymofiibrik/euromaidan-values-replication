"""Turn the plain-text (APA-like) reference list of the v7 paper into references.bib and a key table.
Run from working_v7/: python3 code/make_bib_v7.py"""
import re, json, unicodedata
s = open('paper/paper_values_euromaidan_en_v7.md', encoding='utf8').read()
refs = s[s.index('## References') + 13: s.index('## Appendix A')].strip().split('\n\n')
def ascii(t): return unicodedata.normalize('NFKD', t).encode('ascii', 'ignore').decode()
def names(a):
    a = a.replace(', &', ',').replace(' & ', ', ')
    parts = [p.strip() for p in a.split(',')]
    out = []; i = 0
    while i < len(parts):
        last = parts[i]; first = parts[i + 1] if i + 1 < len(parts) else ''
        out.append(f'{last}, {first}'.strip(', ')); i += 2
    return ' and '.join(out)
def esc(t): return t.replace('&', r'\&').replace('%', r'\%')
entries, keys = [], {}
for r in refs:
    m = re.match(r'(.+?) \((\d{4}[ab]?)(?:, ([^)]+))?\)\. (.+)$', r)
    auth, year, date, rest = m.groups()
    yr = year[:4]; suf = year[4:]
    doi = re.search(r'https://doi\.org/(\S+)$', rest); url = re.search(r'(https?://\S+)$', rest)
    if doi: rest = rest[:doi.start()].strip()
    elif url: rest = rest[:url.start()].strip()
    corporate = not re.search(r', [A-Z]\.', auth)
    first = auth.split(',')[0].split(' (')[0]
    key = ascii(first.split()[-1] if not corporate else ''.join(w[0] for w in first.split() if w[0].isupper())).lower() + yr + suf
    if 'Murtazashvili' in auth: key = 'brickmurtazashvili' + yr
    if key in keys:
        key += {'Keudel':'b','Mateo':'b'}.get(first,'x')
    au = '{' + esc(auth.rstrip('.')) + '}' if corporate else names(auth)
    f = {'author': au, 'date': yr}
    jm = re.match(r'(.+?[.?!]) ([^.]+?), (\d+)(?:\(([^)]+)\))?(?:, ([^.]+))?\.?$', rest)
    bm = re.match(r'(.+?)\. (?:([A-Z][^:]+): )?([^.:]+?)(?: \((.+)\))?\.$', rest)
    if 'In J. Pozsgai' in rest:
        typ = 'incollection'; f.update(title='Political Will for Anti-Corruption Reform', editor='Pozsgai-Alvarez, J. and Bratu, R.',
            booktitle='The Routledge Handbook of Anti-Corruption Research and Practice', pages='303--321', publisher='Routledge')
    elif jm and not rest.startswith('Regulation') and 'data files' not in rest:
        typ = 'article'; t, j, v, n, p = jm.groups()
        f.update(title=t.rstrip('.'), journaltitle=j, volume=v)
        if n: f['number'] = n.replace('–', '--')
        if p: (f.__setitem__('pages', p.replace('–', '--')) if re.match(r'^[\de–-]+$', p) else f.__setitem__('eid', p))
    elif 'Europe-Asia Studies, 1–35' in rest or 'SocArXiv' in rest or 'Working paper' in rest or 'Ukrainska Pravda' in rest or 'MacEwan' in rest:
        typ = None
    elif bm and not rest.startswith('Regulation') and 'data files' not in rest:
        typ = 'book'; t, loc, pub, note = bm.groups(); f.update(title=t, publisher=pub)
        if loc: f['location'] = loc
        if note: f['note'] = note
    else: typ = None
    if typ is None:
        if 'Europe-Asia Studies, 1–35' in rest:
            typ = 'article'; f.update(title=rest.split('. Europe-Asia')[0], journaltitle='Europe-Asia Studies', pages='1--35', pubstate='online first')
        elif 'SocArXiv' in rest: typ = 'online'; f.update(title=rest.split('. SocArXiv')[0], organization='SocArXiv', type='Preprint')
        elif 'Working paper' in rest: typ = 'report'; f.update(title=rest.split(' [Working')[0], type='Working paper', institution='SSRN')
        elif 'Ukrainska Pravda' in rest:
            typ = 'article'; t = rest.split('. Ukrainska')[0]; tm = re.match(r'(.+?) \[(.+)\]$', t)
            f.update(title=tm.group(1), titleaddon='[' + tm.group(2) + ']', journaltitle='Ukrainska Pravda', date='2014-01-14', entrysubtype='newspaper')
        elif rest.startswith('Regulation'):
            typ = 'article'; f.update(title=rest.split('. Official Journal')[0], journaltitle='Official Journal of the European Union', volume='L 133', pages='1--3')
        elif 'data files' in rest:
            typ = 'dataset'; f.update(title=rest.split('. Sikt')[0], publisher='Sikt -- Norwegian Agency for Shared Services in Education and Research')
        else: raise SystemExit('unparsed: ' + r)
    if doi: f['doi'] = doi.group(1)
    elif url: f['url'] = url.group(1)
    if 'Sviatnenko' in auth: f.update(title='Euromaidan Values from a Comparative Perspective', journaltitle='Social, Health, and Communication Studies Journal', volume='1', number='1', pages='41--61'); typ = 'article'
    body = ',\n'.join(f'  {k} = {{{esc(v) if k not in ("author","doi","url") else v}}}' for k, v in f.items())
    entries.append(f'@{typ}{{{key},\n{body}\n}}')
    cite = re.sub(r', [A-Z][^,&]*?\.(?: [A-Z]\.)*', '', auth)  # surname list for matching in-text citations
    keys[key] = {'auth': auth, 'year': year}
open('chicago/references.bib', 'w', encoding='utf8').write('\n\n'.join(entries) + '\n')
json.dump(keys, open('chicago/keys.json', 'w'), indent=1, ensure_ascii=False)
print(len(entries), 'entries')
