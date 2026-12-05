# -*- coding: utf-8 -*-
"""Runs political_panel.py and political_panel_B.py in ONE namespace (part B uses the objects built by part A).
Usage (from article_A_values/analysis): WEIGHT_SCHEME=official python code/run_political_panel.py"""
import os
here = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(here, 'political_panel.py'), encoding='utf-8').read())
exec(open(os.path.join(here, 'political_panel_B.py'), encoding='utf-8').read())
