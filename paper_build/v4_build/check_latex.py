# Static check of a LaTeX folder (no TeX engine needed). Usage: python build/check_latex.py <folder> <main.tex> [report.json]
# Checks: every \includegraphics and \input target exists inside the folder; every \cite key is in the .bib; \begin/\end
# balanced per environment; braces and math delimiters balanced; no Cyrillic; every non-ASCII character is one that
# inputenc(utf8)+T1+textcomp typeset; no absolute paths; no shell-escape; no command outside the known list.
import re, os, sys, json, collections
folder, main = sys.argv[1], sys.argv[2]
KNOWN = set("""raggedright documentclass usepackage onehalfspacing bibliographystyle title author date begin end maketitle noindent textit small section
subsection addcontentsline citep citet footnote item includegraphics textwidth caption label bibliography clearpage appendix renewcommand
thetable thefigure arabic setcounter addtocounter input centering scriptsize toprule midrule bottomrule resizebox ifdim width else fi parbox
raggedleft vspace footnotesize texttt rightarrow Delta alpha beta chi times approx geq leq pm textbackslash""".split())
src = open(os.path.join(folder, main), encoding='utf-8').read()
inputs = re.findall(r'\\input\{([^}]+)\}', src); files = {main: src}
for f in inputs:
    p = os.path.join(folder, f); files[f] = open(p, encoding='utf-8').read() if os.path.exists(p) else None
alltxt = '\n'.join(v for v in files.values() if v)
R = collections.OrderedDict()
gfx = re.findall(r'\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}', alltxt)
R['includegraphics_targets'] = len(gfx); R['includegraphics_missing'] = [g for g in gfx if not os.path.exists(os.path.join(folder, g))]
R['input_targets'] = len(inputs); R['input_missing'] = [f for f, v in files.items() if v is None]
bibs = re.findall(r'\\bibliography\{([^}]+)\}', alltxt); bibkeys = set()
for b in bibs:
    p = os.path.join(folder, b + '.bib'); R.setdefault('bib_missing', [])
    if os.path.exists(p): bibkeys |= set(re.findall(r'@\w+\{([^,\s]+),', open(p, encoding='utf-8').read()))
    else: R['bib_missing'].append(b)
cites = set(k.strip() for m in re.findall(r'\\cite[tp]?\*?(?:\[[^\]]*\])*\{([^}]+)\}', alltxt) for k in m.split(','))
R['cite_keys_used'] = len(cites); R['bib_entries'] = len(bibkeys); R['cite_keys_missing'] = sorted(cites - bibkeys); R['bib_entries_uncited'] = sorted(bibkeys - cites)
envb = collections.Counter(re.findall(r'\\begin\{([^}]+)\}', alltxt)); enve = collections.Counter(re.findall(r'\\end\{([^}]+)\}', alltxt))
R['environments'] = dict(envb); R['environments_unbalanced'] = {k: [envb[k], enve[k]] for k in set(envb) | set(enve) if envb[k] != enve[k]}
bad_nesting = []
for name, t in files.items():
    if not t: continue
    stack = []
    for m in re.finditer(r'\\(begin|end)\{([^}]+)\}', t):
        if m.group(1) == 'begin': stack.append(m.group(2))
        elif not stack or stack.pop() != m.group(2): bad_nesting.append(name)
    if stack: bad_nesting.append(name)
R['environment_nesting_errors'] = sorted(set(bad_nesting))
strip = lambda t: re.sub(r'\\[{}%$&#_]', '', re.sub(r'(?<!\\)%.*', '', t))
R['brace_imbalance'] = {n: strip(t).count('{') - strip(t).count('}') for n, t in files.items() if t and strip(t).count('{') != strip(t).count('}')}
R['odd_math_dollars'] = [n for n, t in files.items() if t and strip(t).count('$') % 2]
R['cyrillic_characters'] = len(re.findall('[\u0400-\u04FF]', alltxt))
OKCH = set('–—‘’“”éèáàäöüïñçæøåÉÖÜłńśćžšč…§°·')
nonascii = collections.Counter(c for c in alltxt if ord(c) > 127)
R['non_ascii_characters'] = dict(nonascii); R['non_ascii_not_typesettable'] = sorted(c for c in nonascii if c not in OKCH)
cmds = collections.Counter(re.findall(r'\\([A-Za-z]+)', alltxt))
R['commands_used'] = len(cmds); R['commands_unknown'] = sorted(c for c in cmds if c not in KNOWN)
R['absolute_paths'] = re.findall(r'\{(/[^}]*|[A-Za-z]:\\[^}]*|~[^}]*)\}', alltxt); R['shell_escape'] = len(re.findall(r'write18|shell-escape|\\immediate', alltxt))
body = re.sub(r'\$[^$]*\$', '', strip(alltxt)); body = re.sub(r'\\(?:includegraphics|input|label|bibliography|citep|citet|texttt)(?:\[[^\]]*\])?\{[^}]*\}', '', body)
R['unescaped_specials_outside_math'] = {ch: len(re.findall(re.escape(ch), re.sub(r'\\begin\{tabular\}.*?\\end\{tabular\}', '', body, flags=re.S) if ch == '&' else body)) for ch in ['_', '^', '&', '#', '~']}
R['unescaped_specials_outside_math'] = {k: v for k, v in R['unescaped_specials_outside_math'].items() if v and k != '~'}
ok = not (R['includegraphics_missing'] or R['input_missing'] or R.get('bib_missing') or R['cite_keys_missing'] or R['environments_unbalanced'] or R['environment_nesting_errors'] or R['brace_imbalance']
          or R['odd_math_dollars'] or R['cyrillic_characters'] or R['non_ascii_not_typesettable'] or R['commands_unknown'] or R['absolute_paths'] or R['shell_escape'] or R['unescaped_specials_outside_math'])
R['static_check_passed'] = bool(ok); R['compiled'] = False
R['note'] = 'Static check only: no TeX engine could be run in the build environment, so the document has NOT been compiled.'
if len(sys.argv) > 3: json.dump(R, open(sys.argv[3], 'w'), indent=1, ensure_ascii=False)
print(json.dumps({k: v for k, v in R.items() if k not in ('environments', 'non_ascii_characters')}, indent=1, ensure_ascii=False)); print('environments:', dict(envb)); print('non-ASCII:', dict(nonascii))
sys.exit(0 if ok else 1)
