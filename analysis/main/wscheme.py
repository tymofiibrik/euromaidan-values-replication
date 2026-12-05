# -*- coding: utf-8 -*-
"""Weight-scheme switch shared by all article-A analysis scripts.
WEIGHT_SCHEME = official (default, main) | raking (sensitivity) | design10 | designall (asymmetry checks).
Results go to OUTDIR (default: output/ for official, output_<scheme>/ otherwise)."""
import os
SCHEME = os.environ.get('WEIGHT_SCHEME', 'official')
assert SCHEME in ('official', 'raking', 'design10', 'designall'), SCHEME
OUT = os.environ.get('OUTDIR', 'output' if SCHEME == 'official' else 'output_' + SCHEME)
HAND = 'handoff' if SCHEME == 'official' else 'handoff_' + SCHEME
os.makedirs(OUT, exist_ok=True); os.makedirs(HAND, exist_ok=True)
def apply(df):
    """Set the working weight w_any to the chosen scheme (round 11: official design weight or raking weight)."""
    df = df.copy(); df['w_any'] = df['w_' + SCHEME]
    return df
