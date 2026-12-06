"""Builds paper_values_euromaidan_en_v7.md from v6 (5 Dec 2026).
Changes: author's requests of 5 Dec (cross-country perspective in abstract and text; voice of
three passages; religion studies in one sentence) and the Problems of Post-Communism
instructions for authors (title page, word count, at most 4 keywords, funding, disclosure,
generative-AI and data availability statements, ethics statement in the Data section).
Literature additions are applied in LIT below. Run from working_v7/paper/."""
import re

s = open('paper_values_euromaidan_en_v6.md', encoding='utf-8').read()


def rep(a, b):
    global s
    if s.count(a) != 1:
        raise SystemExit(f'expected exactly one match ({s.count(a)}): {a[:90]}')
    s = s.replace(a, b)


# ---------- abstract and keywords
rep(s[s.index("Did Ukrainians' basic values change"):s.index("\n", s.index("Did Ukrainians' basic values change"))],
    "Did Ukrainians' basic values change after Euromaidan and after Russia's full-scale invasion? Using the "
    "European Social Survey of 2005–2024, I compare 2013, early 2022 and 2024. Between 2013 "
    "and 2022 power and achievement lost importance, while universalism, self-direction and security gained it, "
    "reversing Ukraine's pre-2013 trend. Values moved in every European country, but of 18 "
    "countries surveyed in the same years only Italy, Great Britain and Portugal moved as far, and none lost as "
    "much on power. The change occurred within birth cohorts and is not explained by sample composition. After "
    "the invasion, values barely changed.")
rep("*Keywords: Euromaidan; Revolution of Dignity; Ukraine; Schwartz values; European Social Survey; Russia's full-scale invasion*",
    "*Keywords: Euromaidan; Ukraine; basic human values; European Social Survey*")

# ---------- Introduction
rep("No one followed up on them, and no one has asked whether the values of the population as a whole changed after Euromaidan. This paper does both.",
    "No one followed up on these studies, and no one asked whether the values of the population as a whole changed after Euromaidan. My paper goes a step further and does both.")

rep("A two-wave panel of 595 persons interviewed before and during the war of 2022 shows that greater personal exposure to the war did not increase religiosity (Karakai and Moskotina 2025). ", "")
rep("A nationwide cross-sectional survey of September 2023 finds only a modest association of war exposure and insecurity with spiritual practices and none with supernatural beliefs (Karakai et al. 2026b). ", "")
rep("A new and growing literature measures how the attitudes, trust and values of Ukrainians responded to the full-scale invasion. ",
    "A new and growing literature measures how the attitudes, trust and values of Ukrainians responded to the full-scale invasion. "
    "Two studies of religiosity find that the war changed less than one might expect: in a two-wave panel of 595 persons interviewed before and during the war of 2022, "
    "greater personal exposure to the war did not increase religiosity (Karakai and Moskotina 2025), and in a nationwide survey of September 2023, "
    "war exposure and insecurity were only modestly associated with spiritual practices and not at all with supernatural beliefs (Karakai et al. 2026b). ")
rep("These studies are quick assessments of the response to the war. Their panel is small, their period begins in January 2022, and they do not yet give a comprehensive description of Ukrainian society and of how its values evolved before the invasion. This is what the present paper adds.",
    "These studies tell us a lot about how Ukrainians reacted to the war, but they are snapshots taken in a hurry. Their panels are small, they start only shortly before the invasion, "
    "and they cannot say where Ukrainian values were heading before it. To see that, one has to go further back, to 2013 and to the years before Euromaidan. This is what I do in this paper.")

rep("I also compare Ukraine with the other countries of the ESS. Over intervals of the same length, few countries moved as far on the value map as Ukraine did between 2013 and 2022, and in no other country of the survey did the importance of power fall as much over the same years.",
    "I also put Ukraine in a European perspective. Values moved in every country of the ESS over these years, and in most of them in the same direction as in Ukraine. "
    "But only a minority moved as far: of the 18 other countries surveyed in both 2012–13 and 2020–22, only Italy, Great Britain and Portugal did. "
    "In none of them did the importance of power fall as much as in Ukraine, and in none did security gain importance.")

# ---------- Findings: was the change unusual?
rep("Over intervals of 7.5 to 10.5 years, the 30 other countries with at least two such rounds give 230 country intervals. Their average move is 0.25 and their median 0.21. Ukraine's move between 2013 and January 2022 is 0.49, larger than 93 per cent of them (Figure 6a).",
    "Every country moves on this map. Over intervals of 7.5 to 10.5 years, the 30 other countries with at least two such rounds give 230 country intervals, "
    "with moves from 0.01 to 0.93, an average of 0.25 and a median of 0.21. Ukraine's move between 2013 and January 2022 is 0.49, larger than 93 per cent of them (Figure 6a). "
    "Only 15 of the 230 intervals, in eight countries, were longer: Latvia, Czechia, Portugal, Bulgaria, Spain, Italy, Finland and Great Britain. "
    "The other 22 countries never moved as far over an interval of similar length.")

rep("Many European countries moved in the same years. Eighteen other countries were surveyed in both Round 6 (2012–13) and Round 10 (2020–22). Their average move was 0.32, and three of them moved further than Ukraine (Italy 0.56, Great Britain 0.52 and Portugal 0.50). Thirteen of the 18 moved in roughly the same direction as Ukraine, so part of Ukraine's change belongs to a European drift. Net of the average European move, however, Ukraine's move is still 0.31, larger than the median move of a European country over a whole decade.",
    "The same holds for the years in which Ukraine changed. Eighteen other countries were surveyed in both Round 6 (2012–13) and Round 10 (2020–22). "
    "All of them moved, from 0.05 (Hungary) to 0.56 (Italy), on average by 0.32. Thirteen of the 18 moved in roughly the same direction as Ukraine, "
    "towards openness to change and care for others, so part of Ukraine's change belongs to a European drift. "
    "But only a minority moved as radically. Italy (0.56, in the opposite direction) and Great Britain (0.52) moved further than Ukraine, Portugal about as far (0.50), "
    "and Lithuania and Bulgaria (0.42) came close. The other 13 countries moved by less than 0.40. "
    "Net of the average European move, Ukraine's move is still 0.31, larger than the median move of a European country over a whole decade.")

rep("The values behind the move make the difference clearer (Figure 7). Between Round 6 and Round 10 the priority of power fell by 0.52 points in Ukraine, the largest fall among the 19 countries, against an average of −0.07 in the other 18 (the next largest fall is Lithuania's, −0.40).",
    "Where Ukraine stands apart is in which values moved (Figure 7). Between Round 6 and Round 10 the priority of power fell by 0.52 points in Ukraine, more than in any of the 18 other countries "
    "(average −0.07). Only Lithuania came close (−0.40). In Great Britain and Portugal power fell by 0.27; in 14 of the remaining 15 countries it changed by less than 0.20 in either direction, "
    "and in Italy it rose by 0.53.")
rep("The combination of a sharp fall in power with a rise in security, against the European trend in security, is specific to Ukraine.",
    "A few countries moved on the value map as far as Ukraine did, but none combined a fall in power of this size with a rise in security, against the European trend in security. "
    "That combination is specific to Ukraine.")

rep("Ukraine's move on the value map (0.49) is larger than 93 per cent of the moves of other ESS countries over intervals of similar length; net of the average European move in the same years it is 0.31.",
    "Ukraine's move on the value map (0.49) is larger than 93 per cent of the moves of other ESS countries over intervals of similar length; only 8 of 30 countries ever moved further over such an interval, "
    "and of the 18 countries surveyed in the same years only Italy, Great Britain and Portugal moved as far. Net of the average European move in the same years it is 0.31.")

# ---------- ethics statement in the Data section (journal requirement)
DATA_END = "\n\n### Measuring values"
rep(DATA_END,
    "\n\nThis study is a secondary analysis of anonymised survey data. The data were collected by the survey organisations, which obtained respondents' informed consent; "
    "the author had no access to information that could identify respondents. Under [AUTHOR: name the rule or body, e.g. the KSE research ethics policy], "
    "secondary analysis of anonymised survey data does not require ethics approval. [AUTHOR: confirm this statement.]" + DATA_END)

# ---------- literature additions (filled in after the literature check)
LIT = [
    ("Its participants came from many groups and regions, and its claims",
     "Its participants came from many groups and regions, drawing on activist networks that had spread across the country in earlier waves of protest (Mateo 2026), and its claims"),
    ("More than a hundred protesters were killed, most of them in February 2014,",
     "More than a hundred protesters were killed, most of them in February 2014 (Kudelia 2018),"),
    ("among those who took part and those who identified with them.",
     "among those who took part and those who identified with them. Public views of the protest were divided, however, and shaped partly by the media people consumed (Onuch, Mateo and Waller 2021)."),
    ("The Association Agreement with the EU was signed in 2014, Ukrainians received visa-free travel to the Schengen area in June 2017, and a series of reforms decentralised local government and created new anti-corruption institutions.",
     "The Association Agreement with the EU was signed in 2014, and the EU expanded its support for state-building and reform in Ukraine (Rabinovych 2019). "
     "Ukrainians received visa-free travel to the Schengen area in June 2017 (European Parliament and Council of the European Union 2017). "
     "A decentralisation reform, launched in 2014 with substantial Western support, amalgamated municipalities into self-governing communities (hromadas) between 2015 and 2020 "
     "and devolved powers and budgets to them (Rabinovych and Gawrich 2023; Keudel and Huss 2025). It is often regarded as the most successful of the post-Euromaidan reforms "
     "(Rabinovych et al. 2025), and its local uptake was itself shaped by exposure to Euromaidan (Vlasenko 2026). New anti-corruption institutions were also created "
     "(Keudel, Grimes and Huss 2025)."),
    ("Before 2014 orientations towards Russia were strongest in the South and East of the country (Kulyk 2016).",
     "Before 2014 orientations towards Russia were strongest in the South and East of the country (Kulyk 2016), and the removal of Soviet monuments after 2014 "
     "provoked a short-lived electoral backlash among voters of Soviet-legacy parties (Rozenas and Vlasenko 2022)."),
    ("Ukrainians rallied around their state (Onuch and Hale 2022).",
     "Ukrainians rallied around their state (Onuch and Hale 2022), and the country continued domestic and EU-related reforms despite the war (Mateo and Onuch 2026)."),
    ("which another stage of the war, even a major one, did not alter.",
     "which another stage of the war, even a major one, did not alter. The second reading agrees with survey evidence that wartime engagement in Ukraine "
     "has gone together with support for democracy and a sense of civic duty (Onuch and Mateo 2026)."),
    # reforms and trust (author's request 3, 5 Dec)
    ("New anti-corruption institutions were also created (Keudel, Grimes and Huss 2025).",
     "New anti-corruption institutions were also created (Keudel, Grimes and Huss 2025). "
     "Several of these reforms changed how citizens saw the state. The new patrol police, created in 2015, durably improved citizens' assessments of corruption in the reformed service, "
     "although the gains spilled over only briefly to other institutions (Pop-Eleches and Robertson 2024). Residents of communities that amalgamated earlier came to trust their local "
     "authorities more and voted more often in local elections, although this trust did not extend to national institutions (Arends et al. 2023). Ukrainians who saw improvements in "
     "administrative services trusted the government more, and experimental evidence suggests that such reforms raise support for it (Dimitrova and Mazepus 2026). The procurement reform, "
     "built around the ProZorro system, drew civil society, business and the state into the joint monitoring of public spending (Brick Murtazashvili et al. 2024). Not every reform "
     "registered with citizens: satisfaction with primary care rose slightly after the health-financing reform of 2017, but not because of it (Anufriyeva et al. 2023). If reforms could "
     "move trust within a few years, a decade of them may also have reached the deeper layer of values."),
]
for a, b in LIT:
    rep(a, b)

# ---------- H4 (author's request 4, 5 Dec): direction towards the protesters and the EU
rep("and it should be larger than the change observed in other European countries over the same years and over intervals of similar length.",
    "and it should be larger than the change observed in other European countries over the same years and over intervals of similar length.\n\n"
    "H3 says whether the change was unusual, but not where values should go. Unlike H1–H3, the last hypothesis states a direction. In December 2013 the values of the Euromaidan protesters "
    "were close to those of the populations of Sweden, Germany and Denmark and far from the Ukrainian average, which lay among the countries low on openness to change; Shestakovskyi called "
    "the protesters radicalised Europeans, and Sviatnenko and Vinogradov expected their values to spread to the rest of society (Shestakovskyi 2014; Shestakovskii 2015; Sviatnenko and "
    "Vinogradov 2014). If the post-Euromaidan period carried the values that the protest expressed, the population should have followed the protesters. H4: between 2013 and January 2022 "
    "Ukraine as a whole should have moved towards the position of the protesters and of the member states of the European Union on the value map, that is, towards openness to change and "
    "self-transcendence, and the distance between Ukraine and the European Union should have shrunk.")
rep("Third, I compare the size and direction of Ukraine's moves with those of the other countries of the ESS over the same years and over intervals of similar length (H3).",
    "Third, I compare the size and direction of Ukraine's moves with those of the other countries of the ESS over the same years and over intervals of similar length (H3), and measure "
    "whether Ukraine moved towards the average position of the member states of the European Union (H4).")
rep("The analysis proceeds in five steps.", "The analysis proceeds in five steps, the third of which has two parts.")

H4_SECTION = (
    "### Did Ukraine move towards Europe?\n\n"
    "H4 expects Ukraine to have moved towards the protesters of December 2013 and towards the member states of the European Union. The protesters were measured only once, so the test "
    "uses the European Union: on the value map of the previous section, I compare Ukraine with the average position of the EU member states surveyed in the same round (Table 4). "
    "The horizontal axis is openness to change minus conservation, and the vertical axis is self-transcendence minus self-enhancement.\n\n"
    "**Table 4. Ukraine and the average of EU member states on the value map, 2005–2024**\n\n"
    "| ESS round | EU states | Openness − conservation: Ukraine | EU | Gap | Self-transcendence − self-enhancement: Ukraine | EU | Gap | Distance |\n"
    "|---|---|---|---|---|---|---|---|---|\n"
    "| Round 2 (2004–05) | 19 | −0.90 | −0.29 | −0.61 | 0.90 | 1.26 | −0.35 | 0.70 |\n"
    "| Round 6 (2012–13) | 20 | −0.61 | −0.33 | −0.28 | 0.57 | 1.17 | −0.60 | 0.66 |\n"
    "| Round 10 (2020–22) | 16 | −0.47 | −0.21 | −0.26 | 1.04 | 1.15 | −0.11 | 0.29 |\n"
    "| Round 11 (2023–24) | 22 | −0.52 | −0.26 | −0.27 | 1.07 | 1.26 | −0.19 | 0.33 |\n\n"
    "*Country means of the two higher-order dimensions in the ESS round; EU: unweighted average of the current member states surveyed in that round. Distance: Euclidean distance between "
    "Ukraine and the EU average. Ukraine in Round 10 is the related study of January–February 2022. With the same 14 member states surveyed in both Rounds 6 and 10, the distance falls from "
    "0.53 to 0.32.*\n\n"
    "Between 2013 and January 2022 the distance between Ukraine and the EU average fell from 0.66 to 0.29, by more than half, and Ukraine's move pointed almost straight at the EU average "
    "of 2012–13 (the cosine of the angle between the two directions is 0.99). By 2022 Ukraine was closer to the EU average than 13 of the 16 EU member states in that round. "
    "In this sense H4 is supported: the population moved where the protesters already stood. The table also shows how it moved. Almost all of the gap closed on the vertical axis, "
    "as power lost importance and universalism gained it (the gap fell from −0.60 to −0.11). On openness to change Ukraine moved too, but so did the European Union, and the gap "
    "stayed at about −0.27 in every round since 2013; Ukraine remained among the least open countries of the survey (19th of 23 in Round 10 and 26th of 30 in Round 11). "
    "Ukrainians came closer to Europeans by caring less about power and more about others, not by catching up on openness, which was the trait that set the protesters apart most. "
    "By 2024 the distance had grown slightly, to 0.33.\n\n")
rep("### What social variables drive the change", H4_SECTION + "### What social variables drive the change")

rep("It was also unusual in Europe: few countries moved as far over a comparable interval, and none combined so sharp a fall in power with a rise in security.",
    "It was also unusual in Europe: few countries moved as far over a comparable interval, and none combined so sharp a fall in power with a rise in security. And it brought Ukraine "
    "closer to the European Union, where the Euromaidan protesters already stood in 2013, mainly because power lost importance and care for others gained it; the gap in openness to change remained.")
rep("*Figure 2. Schwartz's circle of ten basic values and the four higher-order groups. Adjacent values are compatible; opposite values conflict. Drawn after Schwartz (1992) and Schwartz (2012).*",
    "*Figure 2. Schwartz's circle of ten basic values inside four quadrants, one for each higher-order group. Adjacent values are compatible; values in diagonally opposite quadrants "
    "conflict (openness to change against conservation, self-enhancement against self-transcendence). Hedonism shares elements of openness to change and self-enhancement; "
    "it is grouped here with openness, as in the analysis. Drawn after Schwartz (1992) and Schwartz (2012).*")
# renumber later tables (old Table 4 becomes Table 5)
rep("Table 4 sets the hypotheses against the results.", "Table 5 sets the hypotheses against the results.")
rep("**Table 4. The hypotheses and the results**", "**Table 5. The hypotheses and the results**")
row3 = s[s.index("| H3 | Supported |"):]
row3 = row3[:row3.index("\n")]
rep(row3, row3 + "\n| H4 | Partly supported | Between 2013 and January 2022 the distance between Ukraine and the EU average on the value map fell from 0.66 to 0.29, and the move pointed at the EU average. "
    "The gap closed on self-transcendence versus self-enhancement; on openness to change it did not narrow (about −0.27 in 2013, 2022 and 2024) (Table 4). |")

NEW_REFS = [
    "European Parliament and Council of the European Union. (2017). Regulation (EU) 2017/850 of 17 May 2017 amending Regulation (EC) No 539/2001 listing the third countries whose nationals must be in possession of visas when crossing the external borders and those whose nationals are exempt from that requirement (Ukraine). Official Journal of the European Union, L 133, 1–3.",
    "Keudel, O., & Huss, O. (2025). Polycentric crisis response and societal resilience: How local communities address internal displacement in Ukraine due to the Russian full-scale invasion. Post-Soviet Affairs, 41(5), 436–458. https://doi.org/10.1080/1060586X.2025.2480529",
    "Keudel, O., Grimes, M., & Huss, O. (2025). Political will for anti-corruption reform. In J. Pozsgai-Alvarez & R. Bratu (Eds.), The Routledge Handbook of Anti-Corruption Research and Practice (pp. 303–321). Routledge. https://doi.org/10.4324/9781003303275-21",
    "Kudelia, S. (2018). When numbers are not enough: The strategic use of violence in Ukraine's 2014 revolution. Comparative Politics, 50(4), 501–521. https://doi.org/10.5129/001041518823565623",
    "Mateo, E. (2026). 'Together we are many': Activist networks and regional protest in Ukraine 1990–2004. Nationalities Papers, 54(3), 512–535. https://doi.org/10.1017/nps.2025.33",
    "Mateo, E., & Onuch, O. (2026). Introduction: Understanding Ukraine's resistance, resilience, and reform in the face of Russia's war. East European Politics, 42(1), 1–15. https://doi.org/10.1080/21599165.2026.2630843",
    "Onuch, O., & Mateo, E. (2026). A duty to defend: Survey analysis of citizen wartime engagement in Ukraine. East European Politics, 42(1), 63–96. https://doi.org/10.1080/21599165.2026.2618261",
    "Onuch, O., Mateo, E., & Waller, J. G. (2021). Mobilization, mass perceptions, and (dis)information: 'New' and 'old' media consumption patterns and protest. Social Media + Society, 7(2). https://doi.org/10.1177/2056305121999656",
    "Rabinovych, M. (2019). EU's development policy vis-à-vis Ukraine after the Euromaidan: Securitisation, state-building and integration. East European Politics, 35(3), 332–350. https://doi.org/10.1080/21599165.2019.1604338",
    "Rabinovych, M., & Gawrich, A. (2023). The conflict in Eastern Ukraine and international support for the decentralization reform (2014–2022): Theory-guided observations. East European Politics and Societies and Cultures, 37(3), 1036–1058. https://doi.org/10.1177/08883254221139841",
    "Rabinovych, M., Brik, T., Darkovich, A., Hatsko, V., & Savisko, M. (2025). Ukrainian decentralization under martial law: Challenges for regional and local self-governance. Post-Soviet Affairs, 41(5), 411–435. https://doi.org/10.1080/1060586X.2025.2520167",
    "Rozenas, A., & Vlasenko, A. (2022). The real consequences of symbolic politics: Breaking the Soviet past in Ukraine. The Journal of Politics, 84(3), 1263–1277. https://doi.org/10.1086/718210",
    "Vlasenko, A. (2026). Through protest to reform: Euromaidan and decentralization in Ukraine [Working paper]. SSRN. https://doi.org/10.2139/ssrn.6480759",
    "Pop-Eleches, G., & Robertson, G. (2024). Do reforms reduce corruption perceptions? Evidence from police reform in Ukraine. Post-Soviet Affairs, 40(5), 345–361. https://doi.org/10.1080/1060586X.2024.2321833",
    "Arends, H., Brik, T., Herrmann, B., & Rösel, F. (2023). Decentralization and trust in government: Quasi-experimental evidence from Ukraine. Journal of Comparative Economics, 51(4), 1356–1365. https://doi.org/10.1016/j.jce.2023.08.002",
    "Dimitrova, A. L., & Mazepus, H. (2026). Do public administration reforms increase trust in government in transitional settings? Evidence from Ukraine. East European Politics, 42(4), 620–641. https://doi.org/10.1080/21599165.2026.2651094",
    "Brick Murtazashvili, J., Mylovanov, T., Shapoval, N., & Murtazashvili, I. (2024). The political economy of public procurement in Ukraine. Journal of Public Finance and Public Choice, 39(1), 118–138. https://doi.org/10.1332/25156918Y2024D000000005",
    "Anufriyeva, V., Pavlova, M., Chernysh (Stepurko), T., & Groot, W. (2023). Satisfaction with primary health care in Ukraine in 2016–2020: A difference-in-differences analysis on repeated cross-sectional data. Health Policy, 137, 104916. https://doi.org/10.1016/j.healthpol.2023.104916",
]
head, rest = s.split('\n## References\n', 1)
body, tail = rest.split('\n## Appendix A', 1)
entries = [e for e in body.strip().split('\n\n') if e.strip()]
key = lambda e: re.sub(r' +', ' ', re.sub(r'[^a-z0-9 ]', '', re.sub(r'\s*\((\d{4})', r' 0\1', e.lower()).replace('&', '')))
for r in NEW_REFS:
    if r in entries: continue
    i = next((k for k, e in enumerate(entries) if key(e) > key(r)), len(entries))
    entries.insert(i, r)
s = head + '\n## References\n\n' + '\n\n'.join(entries) + '\n\n## Appendix A' + tail

# ---------- declarations before the references (journal order: acknowledgements, declarations, references)
rep("\n## References\n",
    "\n## Funding\n\n[AUTHOR: confirm or replace] No specific funding was obtained for this work.\n\n"
    "## Disclosure Statement\n\n[AUTHOR: confirm] The author reports there are no competing interests to declare.\n\n"
    "## Declaration of Generative AI Use\n\n[AUTHOR: confirm or edit] The author used a generative AI assistant (Claude, Anthropic) to help write and check the analysis code, "
    "to draft and edit parts of the text and figures, and to check references. The author designed the study, reviewed and verified all analyses, text and references, "
    "and takes full responsibility for the content.\n\n"
    "## Data Availability Statement\n\nThe European Social Survey data analysed in this study (Ukraine, Rounds 2–6 and 11, and the Round 10 related study for Ukraine; "
    "other countries, Rounds 1–11) are openly available from the ESS Data Portal at https://ess.sikt.no [AUTHOR: add the dataset editions and DOIs]. "
    "The code that reproduces all results is available from the author on request [AUTHOR: or give the repository link].\n\n"
    "## References\n")

# ---------- author's edits of 5 Dec (third message)
rep("The questionnaire items on values, the face-to-face mode and the probability sampling are those of the ESS, as in the other two rounds used here. [AUTHOR: confirm against the ESS documentation of the related study which parts of the ESS specification were not met.]",
    "The national team applied the ESS protocols to organise the questionnaire items on values, the face-to-face mode and the probability sampling.")
rep("could have understood security differently", "could have understood the concept of security differently")
rep("Benevolence and universalism come next and stay in the first three places in every round. The top of the order did not change. What changed is the lower part of the order and the distances between the values.",
    "The top three values were the same in all three surveys: security, benevolence and universalism. At the same time, the data show volatility in other values. Self-direction became more important and power less important.")
rep("These studies describe the protesters at one moment. They could not observe what happened to the values of the whole population in the years that followed, which I do in this new paper. ", "")
rep("It shows the shift towards openness to change that their maps hinted at.",
    "It shows the shift of the average population towards openness to change, or towards the Euromaidan protest profile, that their maps hinted at.")
rep("*Figure 3. Mean ratings of the ten values in July–August 2013, January–February 2022 and May–July 2024, ordered by the rating of 2013. Scale from 1 (not like me at all) to 6 (very much like me).",
    "*Figure 3. Mean ratings of the ten values in July–August 2013, January–February 2022 and May–July 2024, ordered by the rating of 2013. Scale from 1 (not like me at all) to 6 (very much like me); the axis starts at 3.")

# renumber main-text figures 4 and above (a new Figure 4 is inserted below); appendix figures (A1...) are untouched
def _bump(m):
    f = lambda x: str(int(x) + 1) if int(x) >= 4 else x
    out = m.group(1) + f(m.group(2))
    if m.group(4): out += m.group(3)[:-len(m.group(4))] + f(m.group(4))
    return out
s = re.sub(r'(Figures? )(\d+)((?: and |, | to )(\d+))?', _bump, s)

FIG4 = ("\n\nThe same pattern stands out more clearly when values are measured as priorities rather than as ratings (Figure 4). Following Schwartz's recommendation for the "
        "portrait questionnaire, each respondent's ratings are centred on that respondent's own mean rating of all 21 portraits. Zero is then the person's average value; "
        "a positive score means that the value is more important to the person than his or her values on average, and a negative score that it is less important. Centring "
        "removes differences in how people use the answer scale, which matters here, because respondents of January 2022 gave somewhat higher answers to all portraits than "
        "respondents of 2013. On this measure security, benevolence and universalism are clear priorities in all three rounds, self-direction rises from about zero (0.03) to "
        "a positive priority (0.20 in January 2022 and 0.16 in 2024), and power falls from slightly below the person's average (−0.16), the seventh place, to the lowest "
        "priority of all ten values (−0.68 in both January 2022 and 2024).\n\n"
        "![Figure 4](figures/fig_value_priorities_en.png)\n\n"
        "*Figure 4. Priorities of the ten values in Ukraine in 2013, January–February 2022 and 2024, ordered by the score of 2013: each value's rating minus the respondent's own "
        "mean rating of all 21 portraits (MRAT-centred scores), with 95 per cent confidence intervals. Above zero: more important than the person's average value; below zero: "
        "less important. All territory surveyed in each round; country-level estimates from the file used for the comparison with other countries in Figure 8.*")
cap3_end = s.index("*Figure 3. Mean ratings of the ten values")
cap3_end = s.index("\n", cap3_end)
s = s[:cap3_end] + FIG4 + s[cap3_end:]

# ---------- fourth message of 5 December (final figure numbers)
rep("Every country moves on this map. Over intervals of 7.5 to 10.5 years, the 30 other countries with at least two such rounds give 230 country intervals, with moves from 0.01 to 0.93, an average of 0.25 and a median of 0.21. Ukraine's move between 2013 and January 2022 is 0.49, larger than 93 per cent of them (Figure 7a).",
    "Every country moves on this map. I compare Ukraine's moves with those of other countries in two ways (Figure 7). The first sets each move of Ukraine against all moves of the other ESS countries over intervals of similar length, within one and a half years of Ukraine's interval, whenever they happened (top row of Figure 7). The second sets it against the moves of the other countries surveyed in the same two rounds, that is, over the same years (bottom row). "
    "Ukraine's move between 2013 and January 2022 is 0.49. Over intervals of 7.5 to 10.5 years, the 30 other countries with at least two such rounds give 230 country intervals, with moves from 0.01 to 0.93, an average of 0.25 and a median of 0.21. Ukraine's move is larger than 93 per cent of them (Figure 7b).")
rep("Its move between 2005 and 2013, 0.44, was also large, but it went the other way:",
    "Its move between 2005 and 2013, 0.44, was also large by both standards. It is larger than 93 per cent of the 206 moves of 29 other countries over intervals of 6.5 to 9.5 years (average 0.22, median 0.18; Figure 7a), and larger than the move of every one of the 20 other countries surveyed in both Round 2 (2004–05) and Round 6 (2012–13), whose average was 0.18 (Figure 7d). But it went the other way:")
rep(" The change after 2013 is therefore not a continuation of a trend but a change of direction, as H3 expects.", "")
rep("All of them moved, from 0.05 (Hungary) to 0.56 (Italy), on average by 0.32.",
    "All of them moved, from 0.05 (Hungary) to 0.56 (Italy), on average by 0.32, and Ukraine moved further than 15 of the 18 (Figure 7e).")
rep("Between consecutive rounds no more than three years apart, the 207 country intervals give an average move of 0.13 and a median of 0.10. Ukraine's move between January 2022 and 2024 is 0.06, smaller than 82 per cent of them (Figure 7b), and smaller than the move of 18 of the 20 other countries between Round 10 and Round 11.",
    "Ukraine's move between January 2022 and 2024 is 0.06. Over intervals of 0.5 to 3.5 years, the 31 other countries give 223 country intervals, with an average move of 0.13 and a median of 0.10, and Ukraine's move is smaller than 82 per cent of them (Figure 7c). It is also smaller than the move of 18 of the 20 other countries surveyed in both Round 10 and Round 11, whose average was 0.14 (Figure 7f).")
i = s.index("*Figure 7. Distance moved on the value map of Figure 6.")
j = s.index("*\n", i + 2) + 1
s = s[:i] + ("*Figure 7. Distance moved on the value map of Figure 6, compared in two ways. Top row: moves of the other ESS countries over intervals within one and a half years of Ukraine's interval, whenever they happened: "
    "(a) 6.5 to 9.5 years (206 moves, 29 countries), against Ukraine's move between 2005 and 2013; (b) 7.5 to 10.5 years (230 moves, 30 countries), against Ukraine's move between 2013 and January 2022; "
    "(c) 0.5 to 3.5 years (223 moves, 31 countries), against Ukraine's move between January 2022 and 2024. Bottom row: moves of the other countries surveyed in the same two rounds as Ukraine: "
    "(d) Rounds 2 and 6 (20 countries); (e) Rounds 6 and 10 (18 countries); (f) Rounds 10 and 11 (20 countries). The vertical line marks Ukraine. Positions of Ukraine are computed on all the territory surveyed in each round.*") + s[j:]
rep("In this sense H4 is supported: the population moved where the protesters already stood.",
    "In this sense H4 is supported, i.e. the average population of Ukraine moved where the Euromaidan protesters already stood in terms of values.")
i = s.index("Values changed in the eight and a half years after 2013, and the invasion then changed little.")
j = s.index("\n\n", i) + 2
s = s[:i] + s[j:]
# value groups named with their values
G = {"Conservation": "security, conformity, tradition", "Openness to change": "self-direction, stimulation, hedonism",
     "Self-transcendence": "universalism, benevolence", "Self-enhancement": "power, achievement"}
for g, v in G.items():
    s = s.replace(f"\n| {g} |", f"\n| {g} ({v}) |")
rep("*Figure 10. Mean ratings of the four value groups by year of birth",
    "*Figure 10. Mean ratings of the four value groups (self-enhancement: power and achievement; self-transcendence: universalism and benevolence; openness to change: self-direction, stimulation and hedonism; conservation: security, conformity and tradition) by year of birth")
rep("*Figure 11. Change in the priority of the four value groups between",
    "*Figure 11. Change in the priority of the four value groups (self-enhancement: power and achievement; self-transcendence: universalism and benevolence; openness to change: self-direction, stimulation and hedonism; conservation: security, conformity and tradition) between")
rep("Between 2013 and January 2022 the rating of self-enhancement fell in all five cohorts, and the rating of self-transcendence rose in all five. Openness to change rose in four of the five cohorts (not among people born in 1980–94), and conservation rose",
    "Between 2013 and January 2022 the rating of self-enhancement (power and achievement) fell in all five cohorts, and the rating of self-transcendence (universalism and benevolence) rose in all five. Openness to change (self-direction, stimulation and hedonism) rose in four of the five cohorts (not among people born in 1980–94), and conservation (security, conformity and tradition) rose")
rep("Self-enhancement lost priority in all four macro-regions:",
    "Self-enhancement (power and achievement) lost priority in all four macro-regions:")
rep("Self-transcendence and openness to change gained priority in the West, Centre and South",
    "Self-transcendence (universalism and benevolence) and openness to change (self-direction, stimulation and hedonism) gained priority in the West, Centre and South")

# first mention of each value group in every main-text paragraph names its values
_V = {"openness": "self-direction, stimulation and hedonism", "conservation": "security, conformity and tradition",
      "self-transcendence": "universalism and benevolence", "self-enhancement": "power and achievement"}
_a, _b = s.index('## Introduction'), s.index('## Funding')
_paras = s[_a:_b].split('\n')
for _k, _p in enumerate(_paras):
    if not _p.strip() or _p.lstrip().startswith(('|', '#', '!', '*Figure 2.')) or 'self-direction, stimulation' in _p and 'Figure 1' in _p:
        continue
    for _g, _v in _V.items():
        _pat = r'(?i)\bopenness(?: to change)?\b' if _g == 'openness' else r'(?i)\b' + _g + r'\b'
        _m = re.search(_pat, _p)
        if _m and not _p[_m.end():].startswith(' (') and _v.split(' and ')[0].split(',')[0] not in _p[_m.end():_m.end() + 60]:
            _p = _p[:_m.end()] + f' ({_v})' + _p[_m.end():]
    _paras[_k] = _p
s = s[:_a] + '\n'.join(_paras) + s[_b:]

rep("towards security and conservation (security, conformity and tradition)", "towards conservation (security, conformity and tradition), above all security")

# ---------- fifth message of 5 December
rep(" Emigration is not measured. |", " |")
rep("the exit of Crimea and Donbas from the sample", "the removal of Crimea and Donbas from the sample")
rep("| Hypothesis | Result | Evidence |\n|---|---|---|", "| Hypothesis | What it states | Result | Evidence |\n|---|---|---|---|")
for h, t in [("H1", "Values move in adulthood only slowly, through adaptation and identification with a group"),
             ("H2", "The change reflects who was surveyed: the composition of the sample, migration and the loss of territory"),
             ("H3", "The change of 2013–2022 departs from Ukraine's trend before 2013 and is larger than in other European countries"),
             ("H4", "Ukraine moved towards the protesters and the European Union on the value map")]:
    rep(f"\n| {h} | ", f"\n| {h} | {t} | ")
rep("After the invasion I find no further change in values by the summer of 2024, although change may still occur later.",
    "After the invasion I find no further change in values by the summer of 2024: Ukraine's move between January 2022 and 2024 was smaller than 82 per cent of the moves of other European countries over intervals of similar length. One reading of this stability is a ceiling effect: after so large a move in the years after Euromaidan, the values of Ukrainians had little room left to move in the same direction, although change may still occur later.")
rep("[AUTHOR: confirm or replace] No specific funding was obtained for this work.",
    "No specific funding was obtained for this work. Ukraine's participation in the European Social Survey, which collected the data analysed here, was funded with support from the United Kingdom and Norway [AUTHOR: name the funding bodies and grant numbers].")
rep("[AUTHOR: confirm] The author reports there are no competing interests to declare.", "The author reports there are no competing interests to declare.")
rep("[AUTHOR: confirm or edit] The author used a generative AI assistant (Claude, Anthropic) to help write and check the analysis code, to draft and edit parts of the text and figures, and to check references.",
    "The author used a generative AI assistant (Claude, Anthropic) to help write and check the analysis code and the LaTeX code, to edit parts of the text and figures, and to check references.")
rep("are openly available from the ESS Data Portal at https://ess.sikt.no [AUTHOR: add the dataset editions and DOIs]. The code that reproduces all results is available from the author on request [AUTHOR: or give the repository link].",
    "are openly available from the ESS Data Portal at https://ess.sikt.no [AUTHOR: add the dataset editions and DOIs]. The latest edition of the Round 10 related study for Ukraine (edition 4.0) and the methodology reports of the Ukrainian national team for Rounds 10 and 11 are available at https://github.com/KSE-Sociological-Center/ESS10_Ukraine. The code that reproduces all results, together with country-level aggregates, is available at https://github.com/tymofiibrik/euromaidan-values-replication.")
for start in ["Emigration between 2013 and 2022 is not observed in the ESS.", "The decomposition has limits. The blocks enter in a fixed order"]:
    i = s.index(start); j = s.index("\n\n", i) + 2
    s = s[:i] + s[j:]

# distances of Figure 7 and Table 4 are measured on the theoretical axes (Figure A3), not on the CA map of Figure 6
rep("with the moves of the other countries of the ESS on the same value map (Figure 6), measured as",
    "with the moves of the other countries of the ESS on the two theoretical axes of Schwartz's value circle (Appendix C, Figure A3), measured as")
rep("*Figure 7. Distance moved on the value map of Figure 6, compared in two ways.",
    "*Figure 7. Distance moved on the two theoretical axes of the value circle (Appendix Figure A3), compared in two ways.")
rep("on the value map of the previous section, I compare Ukraine", "on the same two theoretical axes (Appendix Figure A3), I compare Ukraine")
rep("because the first dimension of Figure 3 combines the two theoretical axes", "because the first dimension of Figure 6 combines the two theoretical axes")
rep("The decomposition in Appendix B is carried out on the conventional axes.",
    "The comparisons with other countries in Figure 7 and Table 4 and the decomposition in Appendix B are carried out on these conventional axes.")

# ---------- sixth message of 5 December
rep("No specific funding was obtained for this work. Ukraine's participation in the European Social Survey, which collected the data analysed here, was funded with support from the United Kingdom and Norway [AUTHOR: name the funding bodies and grant numbers].",
    "No specific funding was obtained for this work. The Ukrainian data come from the European Social Survey. The Round 10 related study for Ukraine (January–February 2022) was funded by [AUTHOR: name the funder of the 2022 related study]. In 2022 the General Assembly of ESS ERIC invited Ukraine to take part in Rounds 11 to 13 as a guest country without the central coordination fee, and Ukrainian fieldwork in Round 11 (2023–24) was funded by the UK Economic and Social Research Council (UKRI-ESRC). Ukrainian fieldwork in Round 12 (2025–26), which is not analysed here, is funded by the Norwegian Ministry of Education and Research.")
# Appendix B method, written out
i = s.index("This appendix decomposes the change between 2013 and January 2022 on the two conventional value axes")
j = s.index("Intervals are percentile intervals from 300 bootstrap replications", i)
s = s[:i] + (
    "This appendix decomposes the change between 2013 and January 2022 on the two value axes used in Figure 7 and Table 4 by reweighting. "
    "The question is what the 2013 mean would have been if the 2013 sample had looked like the 2022 sample. A logistic regression predicts, from a respondent's characteristics, "
    "whether the respondent was interviewed in 2013 or in 2022. Each 2013 respondent is then given a weight based on these predicted probabilities, so that the reweighted 2013 sample "
    "has the same distribution of these characteristics as the 2022 sample. The characteristics form four blocks, which are added one at a time (first A, then A and B, and so on): "
    "(A) demography and place: age group, sex, education, settlement type and macro-region, with an age-by-sex interaction; "
    "(B) occupation and work: ISCO major group of the current or last job, paid work, self-employment, supervisory position and household size; "
    "(C) language spoken at home, denomination and religiosity; "
    "(D) vote in the last national election, in three categories: parties oriented to Russia, other parties, and did not vote. Parties oriented to Russia are, in the 2013 survey "
    "(the parliamentary election of 2012), the Party of Regions and the Communist Party of Ukraine; in the 2022 survey (the election of 2019), Opposition Platform – For Life, "
    "Opposition Bloc and the Party of Shariy; and in the 2024 survey, Opposition Platform – For Life and Opposition Bloc (the Party of Shariy was not among the listed options). "
    "Other parties are all other parties named, for example Batkivshchyna, Svoboda and UDAR in 2013 and Servant of the People, European Solidarity, Batkivshchyna and Holos "
    "in 2022 and 2024. The third category also includes respondents who were not eligible to vote or did not answer. "
    "The contribution of a block is how much the reweighted 2013 mean moves when that block is added. Territory is the difference between the 2013 mean on all territory "
    "surveyed and on the 23 common oblasts. Respondents who did not answer a question used in the reweighting are not dropped: a missing answer is treated as a category of "
    "its own, so the analysis keeps every respondent (n = 1641 in 2013 and 1386 in 2022 on the common territory). ") + s[j:]
rep("*Rows 4–9: blocks enter cumulatively in the order A to D, and the contributions depend on that order; the Shapley rows average each block's contribution over all 24 orders.",
    "*Rows 4–9: blocks enter cumulatively in the order A to D, so a block's contribution can depend on the order in which the blocks are added. The Shapley rows average each block's contribution over all 24 possible orders of the four blocks, so that the result no longer depends on the order.")
# drop Appendix C; define the axes in the main text
s = s[:s.index("## Appendix C: Ukraine's Path on the Two Conventional Value Axes")].rstrip() + "\n"
rep(" on the two theoretical axes of Schwartz's value circle (Appendix C, Figure A3), measured as the distance between a country's positions in two rounds.",
    ", measured as the distance between a country's positions in two rounds. These distances are measured not on the map of Figure 6 but on the two axes that Schwartz's theory defines in advance: "
    "the horizontal axis is the priority of openness to change (self-direction, stimulation and hedonism) minus the priority of conservation (security, conformity and tradition), and the vertical axis is the priority of self-transcendence (universalism and benevolence) minus the priority of self-enhancement (power and achievement), "
    "each computed from the 21 portraits centred on the respondent's own mean and averaged by country and round.")
rep("*Figure 7. Distance moved on the two theoretical axes of the value circle (Appendix Figure A3), compared in two ways.",
    "*Figure 7. Distance moved on the two axes of the value circle (openness to change minus conservation; self-transcendence minus self-enhancement), compared in two ways.")
rep("on the same two theoretical axes (Appendix Figure A3), I compare Ukraine", "on the same two axes as in Figure 7, I compare Ukraine")

# value map in black and white (make_fig6_v7.py)
rep("*Figure 6. Ukraine on the value map of Europe, 2005–2024. Grey points are the other 29 countries of Round 11 (2023–24; two-letter country codes). Ukraine: hollow points for 2005, 2006, 2009 and 2011, filled points for 2013, 2022 and 2024",
    "*Figure 6. Ukraine on the value map of Europe, 2005–2024. Grey crosses are the other 29 countries of Round 11 (2023–24; two-letter country codes). Ukraine: hollow circles for 2005, 2006, 2009 and 2011, filled circles for 2013, 2022 and 2024; arrows are dashed before 2013 and solid after")

# ---------- title page with word count
main = s[s.index('## Introduction'):s.index('## Funding')]
refs = s[s.index('## References'):s.index('## Appendix A')]
def words(t):
    t = re.sub(r'!\[[^\]]*\]\([^)]*\)', '', t)
    t = '\n'.join(l for l in t.split('\n') if not l.lstrip().startswith('|') and not l.startswith('*Figure') and not l.startswith('*Table') and not l.startswith('#'))
    return len(re.findall(r"[A-Za-z0-9’'\-–]+", t))
wm, wr = words(main), words(refs)
rep("*Tymofii Brik, Kyiv School of Economics*",
    "Tymofii Brik, Kyiv School of Economics, Kyiv, Ukraine\n\n"
    "Corresponding author: Tymofii Brik, tbrik@kse.org.ua\n\n"
    f"Word count: {wm + wr:,} words (main text and notes {wm:,}; references {wr:,}), excluding the abstract, tables, figure captions and appendices.\n\n"
    "Submitted to the special issue on Euromaidan.")

open('paper_values_euromaidan_en_v7.md', 'w', encoding='utf-8').write(s)
ab = s[s.index('## Abstract') + 12:s.index('*Keywords')].strip()
print('abstract words', len(ab.split()), '| main+notes', wm, '| refs', wr, '| total', wm + wr)
