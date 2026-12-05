"""Prepares the three data files read by values_paper.R from the files of the replication package.
Nothing is computed here: columns are selected, renamed and labelled in English.

Usage: python make_r_data.py <replication package>/article_A_values/analysis  <output folder>
Inputs:  data/values_harmonized_2013_2022_2024.csv, data/ua_pvq_items_r2_r5.csv, output/value_map_ca_means.csv
Outputs: ess_ukraine_2013_2022_2024.csv, ess_ukraine_2005_2011.csv, value_map_country_means.csv, data_dictionary.csv"""
import sys, pandas as pd
A, OUT = sys.argv[1].rstrip('/'), sys.argv[2].rstrip('/')
ITEMS = ['impsafe', 'ipstrgv', 'ipfrule', 'ipbhprp', 'ipmodst', 'imptrad', 'iphlppl', 'iplylfr', 'ipeqopt', 'ipudrst', 'impenv',
         'ipcrtiv', 'impfree', 'impdiff', 'ipadvnt', 'ipgdtim', 'impfun', 'ipshabt', 'ipsuces', 'imprich', 'iprspot']
OBLAST = {'Вінницька': 'Vinnytsia', 'Житомирська': 'Zhytomyr', 'Київська': 'Kyiv oblast', 'Кіровоградська': 'Kirovohrad', 'Полтавська': 'Poltava', 'Сумська': 'Sumy',
          'Черкаська': 'Cherkasy', 'Чернігівська': 'Chernihiv', 'м. Київ': 'Kyiv city', 'Івано-Франківська': 'Ivano-Frankivsk', 'Волинська': 'Volyn',
          'Закарпатська': 'Zakarpattia', 'Львівська': 'Lviv', 'Рівненська': 'Rivne', 'Тернопільська': 'Ternopil', 'Хмельницька': 'Khmelnytskyi',
          'Чернівецька': 'Chernivtsi', 'Дніпропетровська': 'Dnipropetrovsk', 'Харківська': 'Kharkiv', 'Запорізька': 'Zaporizhzhia', 'Миколаївська': 'Mykolaiv',
          'Одеська': 'Odesa', 'Херсонська': 'Kherson', 'Донецька': 'Donetsk', 'Луганська': 'Luhansk', 'Крим': 'Crimea'}
MACRO = {'Захід': 'West', 'Центр': 'Centre', 'Південь': 'South', 'Схід': 'East'}
EDU = {'вища': 'higher', 'середня спец.': 'vocational', 'середня і нижче': 'secondary or lower'}
SETTL = {'велике місто': 'big city', 'мале місто': 'town', 'село': 'village'}

h = pd.read_csv(f'{A}/data/values_harmonized_2013_2022_2024.csv', low_memory=False)
for col, mp in [('oblast', OBLAST), ('macro', MACRO), ('edu3', EDU), ('domicil3', SETTL)]:
    assert set(h[col].dropna().unique()) <= set(mp), (col, set(h[col].dropna().unique()) - set(mp))
d = pd.DataFrame({'idno': h.idno, 'year': h.year, 'weight': h.w_official, 'common_territory': h.common23.fillna(False).astype(bool),
                  'oblast': h.oblast.map(OBLAST), 'macro_region': h.macro.map(MACRO), 'year_of_birth': h.yrbrn, 'age': h.age, 'female': h.female,
                  'education': h.edu3.map(EDU), 'income_decile': h.inc_dec, 'settlement': h.domicil3.map(SETTL), 'employed': h.employed, 'marital_status': h.marsts})
d = pd.concat([d, h[ITEMS]], axis=1)
d.to_csv(f'{OUT}/ess_ukraine_2013_2022_2024.csv', index=False)

u = pd.read_csv(f'{A}/data/ua_pvq_items_r2_r5.csv')
e = pd.concat([pd.DataFrame({'year': u.essround.map({2: 2005, 3: 2006, 4: 2009, 5: 2011}), 'weight': u.pspwght}), u[ITEMS]], axis=1)
assert e.year.notna().all(); e.to_csv(f'{OUT}/ess_ukraine_2005_2011.csv', index=False)

m = pd.read_csv(f'{A}/output/value_map_ca_means.csv')
NAMES = {'v_security': 'Security', 'v_conformity': 'Conformity', 'v_tradition': 'Tradition', 'v_benevolence': 'Benevolence', 'v_universalism': 'Universalism',
         'v_selfdirection': 'Self-direction', 'v_stimulation': 'Stimulation', 'v_hedonism': 'Hedonism', 'v_achievement': 'Achievement', 'v_power': 'Power'}
c = m.rename(columns={'cntry': 'country', 'round': 'ess_round', **NAMES})[['country', 'ess_round'] + list(NAMES.values())]
c.to_csv(f'{OUT}/value_map_country_means.csv', index=False)

D = [('ess_ukraine_2013_2022_2024.csv', 'idno', 'ESS respondent number'), ('ess_ukraine_2013_2022_2024.csv', 'year', 'year of the survey: 2013 (ESS round 6, July-August 2013), 2022 (round 10, January-February 2022), 2024 (round 11, May-July 2024)'),
     ('ess_ukraine_2013_2022_2024.csv', 'weight', 'weight released with the round, scaled to mean 1 within the round: ESS post-stratification weight (pspwght) in 2013 and 2022; ESS design weight in 2024, where pspwght equals dweight'),
     ('ess_ukraine_2013_2022_2024.csv', 'common_territory', 'TRUE if the respondent lives in one of the 23 oblasts surveyed in all three rounds'),
     ('ess_ukraine_2013_2022_2024.csv', 'oblast', 'oblast of residence'), ('ess_ukraine_2013_2022_2024.csv', 'macro_region', 'West, Centre, South or East'),
     ('ess_ukraine_2013_2022_2024.csv', 'year_of_birth', 'year of birth (ESS yrbrn)'), ('ess_ukraine_2013_2022_2024.csv', 'age', 'age in years (ESS agea in 2013 and 2022; 2024 minus year of birth in 2024)'), ('ess_ukraine_2013_2022_2024.csv', 'female', '1 = woman, 0 = man'),
     ('ess_ukraine_2013_2022_2024.csv', 'education', 'from ESS edulvlb: higher (600 and above); vocational (400-599); secondary or lower (below 400)'), ('ess_ukraine_2013_2022_2024.csv', 'income_decile', 'household income decile, 1-10 (ESS hinctnta); empty if not reported'),
     ('ess_ukraine_2013_2022_2024.csv', 'settlement', 'from ESS domicil: big city (1 big city, 2 suburbs); town (3); village (4 village, 5 farm)'), ('ess_ukraine_2013_2022_2024.csv', 'employed', '1 = in paid work (main activity in the last 7 days, ESS mnactic = 1, in 2013 and 2022; ESS pdwrk in 2024)'),
     ('ess_ukraine_2013_2022_2024.csv', 'marital_status', 'ESS marsts: 1 = married, 4 = divorced, 5 = widowed, 6 = never married; empty = question not asked (respondent lives with a partner)'),
     ('ess_ukraine_2013_2022_2024.csv and ess_ukraine_2005_2011.csv', 'impsafe ... iprspot', 'the 21 portraits of the Schwartz questionnaire, original ESS coding: 1 = very much like me ... 6 = not like me at all; 7, 8, 9 = no answer'),
     ('ess_ukraine_2005_2011.csv', 'year', 'year of the survey: 2005 (ESS round 2), 2006 (round 3), 2009 (round 4), 2011 (round 5)'), ('ess_ukraine_2005_2011.csv', 'weight', 'ESS post-stratification weight (pspwght)'),
     ('value_map_country_means.csv', 'country, ess_round', 'ESS country code and round (1-11)'),
     ('value_map_country_means.csv', 'Security ... Power', 'mean rating of the value in that country and round (scale 1-6, 6 = very much like me; respondents with at least 16 valid answers; ESS post-stratification weight)')]
pd.DataFrame(D, columns=['file', 'column', 'meaning']).to_csv(f'{OUT}/data_dictionary.csv', index=False)
print(d.shape, e.shape, c.shape)
