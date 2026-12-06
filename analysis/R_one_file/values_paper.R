# ==============================================================================
# Changes in Values after Revolution and War: Measuring Schwartz's Values
# in Ukraine, 2013-2024
# Tymofii Brik, Kyiv School of Economics. Working version 4 (29 November 2026)
#
# ONE R FILE WITH ALL RESULTS OF THE MAIN TEXT
#
# How to use: open this file in RStudio, set the working directory to the folder
# of this file (Session > Set Working Directory > To Source File Location) and
# run it from top to bottom. Tables are printed in the console and saved to
# results/; figures are saved to results/ as PNG files.
#
# Contents (each part is named after its place in the paper)
#    0  Packages
#    1  Data: building the Ukrainian data set from the ESS files, and reading it
#    2  The 21 portraits, the ten values and the four value groups
#    3  Ratings and priorities of every respondent
#    4  Section "Data": sample sizes, education and age
#    5  FIGURE 1  Ukraine on the value map of Europe, 2005-2024
#    6  TABLE 1   Mean ratings of the ten values, 2005-2013
#    7  TABLE 2   Ratings in 2013, January 2022 and 2024
#    8  FIGURE 2  Change and the part due to the composition of the sample
#    9  FIGURE 3  Birth cohorts
#   10  FIGURE 4  Macro-regions
# ==============================================================================


# ------------------------------------------------------------------------------
# 0  PACKAGES
# ------------------------------------------------------------------------------

library(tidyverse)   # data handling and figures

dir.create("results", showWarnings = FALSE)


# ------------------------------------------------------------------------------
# 1  DATA
# ------------------------------------------------------------------------------

# 1.1 BUILD THE UKRAINIAN DATA SET FROM THE ESS FILES (2013, 2022, 2024)
#
# Put three files from the ESS Data Portal (https://ess.sikt.no, free
# registration) into the folder raw/ next to this file:
#   raw/ESS6UA.sav        Round 6, Ukraine, July-August 2013 (edition 2.1)
#   raw/ESS10UAe3_0.sav   Round 10 related study, Ukraine, January-February 2022
#                         (also at github.com/KSE-Sociological-Center/ESS10_Ukraine)
#   raw/ESS11e04_2.sav    Round 11, integrated file, edition 4.2 (all countries;
#                         only Ukraine, May-July 2024, is used)
# The result is data/ess_ukraine_2013_2022_2024.csv. If the folder raw/ is
# missing, this step is skipped and the saved file is read in 1.2.

if (file.exists("raw/ESS6UA.sav")) {

  library(haven)   # reads SPSS files

  # The 21 portraits (in Round 11 their names end in "a": impsafea, ...)
  portraits <- c("impsafe", "ipstrgv", "ipfrule", "ipbhprp", "ipmodst", "imptrad",
                 "iphlppl", "iplylfr", "ipeqopt", "ipudrst", "impenv", "ipcrtiv",
                 "impfree", "impdiff", "ipadvnt", "ipgdtim", "impfun", "ipshabt",
                 "ipsuces", "imprich", "iprspot")

  # Region codes of the ESS -> oblast
  oblasts_2013_2022 <- tribble(
    ~region, ~oblast,
    "UA01", "Crimea",          "UA02", "Vinnytsia",       "UA03", "Volyn",
    "UA04", "Dnipropetrovsk",  "UA05", "Donetsk",         "UA06", "Zhytomyr",
    "UA07", "Zakarpattia",     "UA08", "Zaporizhzhia",    "UA09", "Ivano-Frankivsk",
    "UA10", "Kyiv oblast",     "UA11", "Kirovohrad",      "UA12", "Luhansk",
    "UA13", "Lviv",            "UA14", "Mykolaiv",        "UA15", "Odesa",
    "UA16", "Poltava",         "UA17", "Rivne",           "UA18", "Sumy",
    "UA19", "Ternopil",        "UA20", "Kharkiv",         "UA21", "Kherson",
    "UA22", "Khmelnytskyi",    "UA23", "Cherkasy",        "UA24", "Chernivtsi",
    "UA25", "Chernihiv",       "UA26", "Kyiv city")

  oblasts_2024 <- tribble(
    ~region, ~oblast,
    "UA11", "Poltava",         "UA12", "Sumy",            "UA13", "Kharkiv",
    "UA14", "Chernihiv",       "UA31", "Dnipropetrovsk",  "UA32", "Zaporizhzhia",
    "UA33", "Kirovohrad",      "UA41", "Mykolaiv",        "UA42", "Odesa",
    "UA43", "Kherson",         "UA51", "Vinnytsia",       "UA52", "Ternopil",
    "UA53", "Khmelnytskyi",    "UA61", "Kyiv oblast",     "UA62", "Cherkasy",
    "UA63", "Kyiv city",       "UA71", "Zakarpattia",     "UA72", "Ivano-Frankivsk",
    "UA73", "Lviv",            "UA74", "Chernivtsi",      "UA81", "Volyn",
    "UA82", "Zhytomyr",        "UA83", "Rivne")

  # Oblast -> macro-region (paper: section "Is the change the same across regions?")
  macro_regions <- tribble(
    ~oblast, ~macro_region,
    "Chernivtsi", "West", "Ivano-Frankivsk", "West", "Khmelnytskyi", "West",
    "Lviv", "West", "Rivne", "West", "Ternopil", "West", "Volyn", "West",
    "Zakarpattia", "West",
    "Cherkasy", "Centre", "Chernihiv", "Centre", "Kirovohrad", "Centre",
    "Kyiv oblast", "Centre", "Poltava", "Centre", "Sumy", "Centre",
    "Vinnytsia", "Centre", "Zhytomyr", "Centre", "Kyiv city", "Centre",
    "Crimea", "South", "Kherson", "South", "Mykolaiv", "South", "Odesa", "South",
    "Zaporizhzhia", "South",
    "Dnipropetrovsk", "East", "Donetsk", "East", "Kharkiv", "East", "Luhansk", "East")

  # Read the three rounds. zap_labels() turns SPSS labelled numbers into plain numbers.
  r2013 <- read_sav("raw/ESS6UA.sav", encoding = "CP1251") %>% zap_labels() %>% mutate(year = 2013)   # Cyrillic labels
  r2022 <- read_sav("raw/ESS10UAe3_0.sav") %>% zap_labels() %>% mutate(year = 2022)
  r2024 <- read_sav("raw/ESS11e04_2.sav",
                    col_select = c(cntry, idno, region, pspwght, yrbrn, gndr, edulvlb,
                                   hinctnta, domicil, pdwrk, marsts, ends_with("a"))) %>%
    zap_labels() %>%
    filter(cntry == "UA") %>%
    mutate(year = 2024)

  # Round 11: drop the "a" at the end of the portrait names
  names(r2024)[names(r2024) %in% paste0(portraits, "a")] <-
    str_remove(names(r2024)[names(r2024) %in% paste0(portraits, "a")], "a$")

  # 2013 and 2022: age as asked (above 100 set to missing); paid work = main activity in the last 7 days is paid work
  r2013 <- r2013 %>%
    left_join(oblasts_2013_2022, by = "region") %>%
    mutate(age = ifelse(agea <= 100, agea, NA),   # one 2013 respondent aged 102: missing
           employed = ifelse(mnactic < 60, as.numeric(mnactic == 1), NA))
  r2022 <- r2022 %>%
    left_join(oblasts_2013_2022, by = "region") %>%
    mutate(age = ifelse(agea <= 100, agea, NA),   # one 2013 respondent aged 102: missing
           employed = ifelse(mnactic < 60, as.numeric(mnactic == 1), NA))

  # 2024: age from the year of birth; paid work as ticked in the list of activities
  r2024 <- r2024 %>%
    left_join(oblasts_2024, by = "region") %>%
    mutate(age = ifelse(yrbrn < 7777, 2024 - yrbrn, NA),
           employed = pdwrk)

  # The same columns for all three rounds
  ess_2013_2024 <- bind_rows(r2013, r2022, r2024) %>%
    left_join(macro_regions, by = "oblast") %>%
    group_by(year) %>%
    mutate(weight = pspwght / mean(pspwght)) %>%   # weight with mean 1 in each round
    ungroup() %>%
    mutate(
      common_territory = !(oblast %in% c("Crimea", "Donetsk", "Luhansk")),
      year_of_birth = ifelse(yrbrn < 7777, yrbrn, NA),
      female = case_when(gndr == 2 ~ 1, gndr == 1 ~ 0),
      education = case_when(is.na(edulvlb) | edulvlb >= 5555 ~ NA_character_,
                            edulvlb >= 600 ~ "higher",
                            edulvlb >= 400 ~ "vocational",
                            TRUE ~ "secondary or lower"),
      income_decile = ifelse(hinctnta <= 10, hinctnta, NA),
      settlement = case_when(domicil %in% c(1, 2) ~ "big city",
                             domicil == 3 ~ "town",
                             domicil %in% c(4, 5) ~ "village"),
      marital_status = ifelse(marsts < 60, marsts, NA)) %>%
    select(idno, year, weight, common_territory, oblast, macro_region,
           year_of_birth, age, female, education, income_decile, settlement,
           employed, marital_status, all_of(portraits))

  write_csv(ess_2013_2024, "data/ess_ukraine_2013_2022_2024.csv", na = "")
  cat("Built data/ess_ukraine_2013_2022_2024.csv:", nrow(ess_2013_2024), "respondents\n")
}

# 1.2 READ THE DATA

# European Social Survey, Ukraine, 2013 (round 6), January-February 2022 (round 10)
# and 2024 (round 11): one row per respondent (built in 1.1)
ess_2013_2024 <- read_csv("data/ess_ukraine_2013_2022_2024.csv",
                          guess_max = 10000, show_col_types = FALSE)

# European Social Survey, Ukraine, 2005, 2006, 2009 and 2011 (rounds 2 to 5):
# the 21 portraits and the weight
ess_2005_2011 <- read_csv("data/ess_ukraine_2005_2011.csv", show_col_types = FALSE)

# Mean ratings of the ten values in every ESS country and round (279 rows),
# used only for the value map (Figure 1)
country_means <- read_csv("data/value_map_country_means.csv", show_col_types = FALSE)

# Every column of the three files is described in data/data_dictionary.csv.
# weight = the weight released with each round: ESS post-stratification weight
#          in 2005-2022; ESS design weight in 2024 (paper: note under Table 2)


# ------------------------------------------------------------------------------
# 2  THE 21 PORTRAITS, THE TEN VALUES AND THE FOUR VALUE GROUPS
#    (paper: section "Measuring values")
# ------------------------------------------------------------------------------

value_key <- tribble(
  ~item,     ~value,           ~group,               ~portrait,
  "impsafe", "Security",       "Conservation",       "to live in safe surroundings",
  "ipstrgv", "Security",       "Conservation",       "a strong government that ensures safety",
  "ipfrule", "Conformity",     "Conservation",       "to do what one is told and follow rules",
  "ipbhprp", "Conformity",     "Conservation",       "to behave properly",
  "ipmodst", "Tradition",      "Conservation",       "to be humble and modest",
  "imptrad", "Tradition",      "Conservation",       "to follow traditions and customs",
  "iphlppl", "Benevolence",    "Self-transcendence", "to help people and care for their well-being",
  "iplylfr", "Benevolence",    "Self-transcendence", "to be loyal to friends",
  "ipeqopt", "Universalism",   "Self-transcendence", "that people are treated equally",
  "ipudrst", "Universalism",   "Self-transcendence", "to understand different people",
  "impenv",  "Universalism",   "Self-transcendence", "to care for nature and the environment",
  "ipcrtiv", "Self-direction", "Openness to change", "to think up new ideas and be creative",
  "impfree", "Self-direction", "Openness to change", "to make one's own decisions and be free",
  "impdiff", "Stimulation",    "Openness to change", "to try new and different things",
  "ipadvnt", "Stimulation",    "Openness to change", "to seek adventures and an exciting life",
  "ipgdtim", "Hedonism",       "Openness to change", "to have a good time",
  "impfun",  "Hedonism",       "Openness to change", "to seek fun and pleasure",
  "ipshabt", "Achievement",    "Self-enhancement",   "to show abilities and be admired",
  "ipsuces", "Achievement",    "Self-enhancement",   "to be successful",
  "imprich", "Power",          "Self-enhancement",   "to be rich",
  "iprspot", "Power",          "Self-enhancement",   "to get respect from others"
)

ten_values  <- unique(value_key$value)
four_groups <- unique(value_key$group)


# ------------------------------------------------------------------------------
# 3  RATINGS AND PRIORITIES OF EVERY RESPONDENT
#    (paper: section "Measuring values")
#
#    rating   = answer reversed so that 1 = not like me at all, 6 = very much like me;
#               the rating of a value is the mean of its portraits,
#               the rating of a value group is the mean of its values
#    priority = rating minus the respondent's own mean rating of all 21 portraits
# ------------------------------------------------------------------------------

# 3.1 All respondents of the seven rounds in one table
respondents <- bind_rows(ess_2005_2011, ess_2013_2024) %>%
  mutate(
    person = row_number(),
    # 23 oblasts surveyed in 2013, 2022 and 2024 (not defined for 2005-2011)
    common_territory = replace_na(common_territory, FALSE),
    macro_region = factor(macro_region, levels = c("West", "Centre", "South", "East")),
    cohort = cut(year_of_birth, breaks = c(-Inf, 1949, 1964, 1979, 1994, Inf),
                 labels = c("before 1950", "1950-64", "1965-79", "1980-94", "1995 and later")),
    age_group = cut(age, breaks = c(14, 24, 34, 44, 54, 64, 120),
                    labels = c("15-24", "25-34", "35-44", "45-54", "55-64", "65+")),
    income_group = case_when(is.na(income_decile) ~ "not reported",
                             income_decile <= 4   ~ as.character(income_decile),
                             income_decile <= 6   ~ "5-6",
                             TRUE                 ~ "7-10"),
    marital = case_when(marital_status == 1            ~ "married",
                        marital_status %in% c(4, 5, 6) ~ "not married",
                        TRUE                           ~ "not asked (lives with a partner)"),
    employed = replace_na(employed, 0),
    # respondents with all characteristics used in parts 8 and 9
    complete_profile = !is.na(age) & !is.na(female) & !is.na(education) &
                       !is.na(settlement) & !is.na(macro_region)
  )

# 3.2 One row per respondent and portrait; the answer is reversed
answers <- respondents %>%
  select(person, all_of(value_key$item)) %>%
  pivot_longer(-person, names_to = "item", values_to = "answer") %>%
  mutate(rating = if_else(answer >= 1 & answer <= 6, 7 - answer, NA_real_)) %>%
  left_join(value_key, by = "item")

# 3.3 Number of valid answers and the respondent's own mean rating of all portraits
own_ratings <- answers %>%
  group_by(person) %>%
  summarise(valid_items = sum(!is.na(rating)),
            own_mean    = mean(rating, na.rm = TRUE))

# 3.4 Ratings of the ten values and of the four value groups
value_ratings <- answers %>%
  group_by(person, group, value) %>%
  summarise(rating = mean(rating, na.rm = TRUE), .groups = "drop") %>%
  mutate(rating = if_else(is.nan(rating), NA_real_, rating))

# a group rating is missing if one of its values has no valid answer
group_ratings <- value_ratings %>%
  group_by(person, group) %>%
  summarise(rating = mean(rating), .groups = "drop")

# 3.5 One row per respondent and indicator (ten values + four groups)
scores <- bind_rows(
  value_ratings %>% transmute(person, indicator = value, kind = "value", rating),
  group_ratings %>% transmute(person, indicator = group, kind = "group", rating)
) %>%
  filter(!is.na(rating)) %>%
  left_join(own_ratings, by = "person") %>%
  left_join(respondents %>% select(-all_of(value_key$item)), by = "person") %>%
  mutate(priority  = rating - own_mean,
         indicator = factor(indicator, levels = c(ten_values, four_groups)))


# ------------------------------------------------------------------------------
# 4  SECTION "DATA": SAMPLE SIZES; SECTION "WHAT IS THE DRIVER OF CHANGE?",
#    first paragraph: higher education and age in the three rounds
# ------------------------------------------------------------------------------

sample_description <- respondents %>%
  filter(common_territory) %>%
  group_by(year) %>%
  summarise(respondents          = n(),
            higher_education_pct = 100 * weighted.mean(education == "higher", weight, na.rm = TRUE),
            mean_age_unweighted  = mean(age, na.rm = TRUE))

cat("\nSECTION 'DATA'. Respondents on the 23 oblasts surveyed in all three rounds;\n",
    "share with higher education (weighted, %) and mean age (unweighted)\n")
print(as.data.frame(sample_description), digits = 3, row.names = FALSE)


# ------------------------------------------------------------------------------
# 5  FIGURE 1  UKRAINE ON THE VALUE MAP OF EUROPE, 2005-2024
#    (paper: section "Ukraine on the value map of Europe since 2005")
#
#    Correspondence analysis of the table "country-round by ten values",
#    fitted once to all 279 country-rounds of ESS rounds 1-11. It is written
#    out with svd() so that every step is visible. The bootstrap bars of the
#    published figure need the raw ESS files and are not drawn here.
# ------------------------------------------------------------------------------

mean_table <- as.matrix(country_means %>% select(all_of(ten_values)))

shares        <- mean_table / sum(mean_table)
row_mass      <- rowSums(shares)
column_mass   <- colSums(shares)
residuals     <- (shares - row_mass %o% column_mass) / sqrt(row_mass %o% column_mass)
decomposition <- svd(residuals)

# share of inertia carried by each dimension
inertia_share <- decomposition$d^2 / sum(decomposition$d^2)

# positions of the ten values on the two dimensions (standard coordinates)
value_axes <- decomposition$v[, 1:2] / sqrt(column_mass)

# orientation of the map: hedonism on the right, power at the top
if (value_axes[ten_values == "Hedonism", 1] < 0) value_axes[, 1] <- -value_axes[, 1]
if (value_axes[ten_values == "Power", 2] < 0)    value_axes[, 2] <- -value_axes[, 2]

# position of every country-round: its profile of ratings projected on the two dimensions
profiles    <- mean_table / rowSums(mean_table)
coordinates <- profiles %*% value_axes

value_map <- country_means %>%
  select(country, ess_round) %>%
  mutate(dimension_1 = coordinates[, 1],      # conservation <-> openness to change
         dimension_2 = coordinates[, 2])      # care for others <-> self-enhancement

ukraine_path <- value_map %>%
  filter(country == "UA") %>%
  arrange(ess_round) %>%
  mutate(year   = c(2005, 2006, 2009, 2011, 2013, 2022, 2024),   # ESS rounds 2, 3, 4, 5, 6, 10, 11
         period = if_else(year <= 2011, "Ukraine 2005-2011", "Ukraine 2013, 2022, 2024"))

other_countries <- value_map %>% filter(ess_round == 11, country != "UA")

cat("\nFIGURE 1. Ukraine's position on the value map (dimension 1: conservation - openness;\n",
    "dimension 2: care for others - self-enhancement). Share of inertia of the two dimensions:",
    round(inertia_share[1:2], 3), "\n")
print(as.data.frame(ukraine_path %>% select(year, dimension_1, dimension_2)), digits = 3, row.names = FALSE)

# Text after Table 2: "the fall of power accounts for 53 per cent of the move to the right"
profile_2013 <- profiles[country_means$country == "UA" & country_means$ess_round == 6, ]
profile_2022 <- profiles[country_means$country == "UA" & country_means$ess_round == 10, ]
move_right   <- tibble(value        = ten_values,
                       contribution = (profile_2022 - profile_2013) * value_axes[, 1]) %>%
  mutate(share_of_move_pct = 100 * contribution / sum(contribution)) %>%
  arrange(desc(share_of_move_pct))

cat("\nTEXT. Move to the right on the map, 2013 -> January 2022: contribution of each value (%)\n")
print(as.data.frame(move_right), digits = 3, row.names = FALSE)

figure_1 <- ggplot() +
  geom_hline(yintercept = 0, colour = "grey85") +
  geom_vline(xintercept = 0, colour = "grey85") +
  geom_point(data = other_countries, aes(dimension_1, dimension_2), shape = 4, colour = "grey45") +   # crosses: print in black and white
  geom_text(data = other_countries, aes(dimension_1, dimension_2, label = country),
            colour = "grey40", size = 2.6, vjust = -0.9) +
  geom_path(data = ukraine_path, aes(dimension_1, dimension_2), colour = "black",
            arrow = arrow(length = unit(0.18, "cm"), type = "closed")) +
  geom_point(data = ukraine_path, aes(dimension_1, dimension_2, shape = period),
             colour = "black", fill = "black", size = 2.6) +
  geom_text(data = ukraine_path, aes(dimension_1, dimension_2, label = year),
            colour = "black", size = 3, hjust = 1.25) +
  scale_shape_manual(values = c("Ukraine 2005-2011" = 1, "Ukraine 2013, 2022, 2024" = 21), name = NULL) +
  coord_equal(xlim = c(-0.10, 0.10), ylim = c(-0.07, 0.07)) +
  labs(title = "Figure 1. Ukraine on the value map of Europe, 2005-2024",
       subtitle = "Crosses: the other countries of ESS Round 11 (2023-24); circles: Ukraine",
       x = "Conservation  <-  ->  Openness to change",
       y = "Care for others  <-  ->  Self-enhancement") +
  theme_minimal() +
  theme(legend.position = "bottom")

ggsave("results/figure_1_value_map.png", figure_1, width = 8, height = 6, dpi = 200, bg = "white")
write_csv(value_map, "results/figure_1_value_map_coordinates.csv")


# ------------------------------------------------------------------------------
# 6  TABLE 1  MEAN RATINGS OF THE TEN VALUES IN UKRAINE, 2005-2013
#    (all territory surveyed in each round; respondents with at least 16 valid
#    answers; ESS post-stratification weight)
#
#    Test of a change between two rounds, used in all tables:
#    difference of two weighted means; its standard error uses the weighted
#    variance of each round (see variance and effective_n below).
# ------------------------------------------------------------------------------

table_1 <- scores %>%
  filter(kind == "value", year <= 2013, valid_items >= 16) %>%
  group_by(indicator, year) %>%
  summarise(n           = n(),
            average     = weighted.mean(rating, weight),
            variance    = sum(weight * (rating - average)^2) / sum(weight),
            effective_n = sum(weight)^2 / sum(weight^2),
            .groups = "drop") %>%
  mutate(se_squared = variance / effective_n) %>%
  pivot_wider(id_cols = indicator, names_from = year,
              values_from = c(average, se_squared, n)) %>%
  mutate(change_points  = average_2013 - average_2005,
         change_percent = 100 * change_points / average_2005,
         p_value        = 2 * pnorm(-abs(change_points / sqrt(se_squared_2005 + se_squared_2013)))) %>%
  select(value = indicator, average_2005, average_2006, average_2009, average_2011, average_2013,
         change_points, change_percent, p_value, n_2005, n_2013)

cat("\nTABLE 1. Mean ratings of the ten values in Ukraine, 2005-2013 (scale 1-6)\n")
print(as.data.frame(table_1), digits = 3, row.names = FALSE)
write_csv(table_1, "results/table_1.csv")


# ------------------------------------------------------------------------------
# 7  TABLE 2  RATINGS IN JULY-AUGUST 2013, JANUARY-FEBRUARY 2022
#    AND MAY-JULY 2024, AND THEIR CHANGE
#    (paper: section "Change after Euromaidan and after the invasion";
#    23 oblasts surveyed in all three rounds; at least 16 valid answers)
# ------------------------------------------------------------------------------

# 7.1 Means of ratings and of priorities in each round
round_means <- scores %>%
  filter(common_territory, valid_items >= 16) %>%
  pivot_longer(c(rating, priority), names_to = "scale", values_to = "score") %>%
  group_by(scale, indicator, year) %>%
  summarise(n           = n(),
            average     = weighted.mean(score, weight),
            variance    = sum(weight * (score - average)^2) / sum(weight),
            effective_n = sum(weight)^2 / sum(weight^2),
            .groups = "drop") %>%
  mutate(se_squared = variance / effective_n)

# 7.2 Change 2013 -> January 2022 and January 2022 -> 2024
changes <- round_means %>%
  pivot_wider(id_cols = c(scale, indicator), names_from = year,
              values_from = c(average, se_squared, n)) %>%
  mutate(change_2013_2022  = average_2022 - average_2013,
         percent_2013_2022 = 100 * change_2013_2022 / average_2013,
         se_2013_2022      = sqrt(se_squared_2013 + se_squared_2022),
         p_2013_2022       = 2 * pnorm(-abs(change_2013_2022 / se_2013_2022)),
         change_2022_2024  = average_2024 - average_2022,
         percent_2022_2024 = 100 * change_2022_2024 / average_2022,
         se_2022_2024      = sqrt(se_squared_2022 + se_squared_2024),
         p_2022_2024       = 2 * pnorm(-abs(change_2022_2024 / se_2022_2024)))

# 7.3 Table 2: ratings, and the change in priority in the last two columns
table_2 <- changes %>%
  filter(scale == "rating") %>%
  select(indicator, average_2013, average_2022, average_2024,
         change_2013_2022, percent_2013_2022, p_2013_2022,
         change_2022_2024, percent_2022_2024, p_2022_2024) %>%
  left_join(changes %>%
              filter(scale == "priority") %>%
              select(indicator,
                     priority_change_2013_2022 = change_2013_2022, priority_p_2013_2022 = p_2013_2022,
                     priority_change_2022_2024 = change_2022_2024, priority_p_2022_2024 = p_2022_2024),
            by = "indicator")

cat("\nTABLE 2. Mean ratings in 2013, January 2022 and 2024, change in points and per cent,\n",
    "and change in priority (23 oblasts surveyed in all three rounds)\n")
print(as.data.frame(table_2), digits = 2, row.names = FALSE)
write_csv(table_2, "results/table_2.csv")

cat("\nTEXT after Table 2 and Table 3 (H1). Number of the 14 indicators that changed (p < 0.05)\n",
    "and the largest change, for ratings and for priorities\n")
print(as.data.frame(changes %>%
                      group_by(scale) %>%
                      summarise(changed_2013_2022        = sum(p_2013_2022 < 0.05),
                                changed_2022_2024        = sum(p_2022_2024 < 0.05),
                                largest_change_2013_2022 = max(abs(change_2013_2022)),
                                largest_change_2022_2024 = max(abs(change_2022_2024)))),
      digits = 2, row.names = FALSE)

# 7.4 Text: "respondents of January 2022 gave somewhat higher answers to all 21 portraits"
#     (respondents of Table 2: at least 16 valid answers)
all_portraits <- own_ratings %>%
  left_join(respondents %>% select(person, year, weight, common_territory), by = "person") %>%
  filter(common_territory, valid_items >= 16) %>%
  group_by(year) %>%
  summarise(average     = weighted.mean(own_mean, weight),
            variance    = sum(weight * (own_mean - average)^2) / sum(weight),
            effective_n = sum(weight)^2 / sum(weight^2)) %>%
  mutate(se_squared = variance / effective_n,
         change     = average - lag(average),
         p_value    = 2 * pnorm(-abs(change / sqrt(se_squared + lag(se_squared)))))

cat("\nTEXT. Mean rating of all 21 portraits by round, change from the previous round and its p-value\n")
print(as.data.frame(all_portraits %>% select(year, average, change, p_value)), digits = 3, row.names = FALSE)


# ------------------------------------------------------------------------------
# 8  FIGURE 2  CHANGE 2013 -> JANUARY 2022 AND THE PART DUE TO THE CHANGED
#    COMPOSITION OF THE SAMPLE (Kitagawa-Oaxaca-Blinder decomposition)
#    (paper: section "What is the driver of change?", second paragraph;
#    Table 3, H2)
#
#    Steps for each indicator:
#    (1) regress the rating on the characteristics and on the round (pooled, weighted);
#    (2) take the difference between 2022 and 2013 in the mean of every characteristic;
#    (3) composition part = sum of (2) multiplied by the coefficients of (1).
#    The interval comes from a bootstrap of respondents within each round. The
#    paper reports the bootstrap of the Python script; R draws its own samples,
#    so the limits can differ in the second decimal.
# ------------------------------------------------------------------------------

bootstrap_draws <- 200
set.seed(2026)

composition <- tibble()

for (one_indicator in c(ten_values, four_groups)) {

  sample_2013_2022 <- scores %>%
    filter(indicator == one_indicator, common_territory, complete_profile,
           valid_items >= 16, year %in% c(2013, 2022))

  characteristics <- model.matrix(~ age_group + female + education + income_group + settlement +
                                    macro_region + employed + marital, data = sample_2013_2022)[, -1]
  rating <- sample_2013_2022$rating
  weight <- sample_2013_2022$weight
  later  <- as.numeric(sample_2013_2022$year == 2022)

  # (1) pooled regression
  coefficients <- coef(lm(rating ~ characteristics + later, weights = weight))[2:(ncol(characteristics) + 1)]
  # (2) weighted means of the characteristics in each round
  means_2013 <- colSums(characteristics[later == 0, ] * weight[later == 0]) / sum(weight[later == 0])
  means_2022 <- colSums(characteristics[later == 1, ] * weight[later == 1]) / sum(weight[later == 1])
  # (3) composition part and total change
  composition_part <- sum((means_2022 - means_2013) * coefficients)
  total_change     <- weighted.mean(rating[later == 1], weight[later == 1]) -
                      weighted.mean(rating[later == 0], weight[later == 0])

  # bootstrap interval of the composition part
  bootstrap_parts <- numeric(bootstrap_draws)
  for (draw in 1:bootstrap_draws) {
    rows <- c(sample(which(later == 0), replace = TRUE), sample(which(later == 1), replace = TRUE))
    x <- characteristics[rows, ]; y <- rating[rows]; w <- weight[rows]; l <- later[rows]
    b <- coef(lm(y ~ x + l, weights = w))[2:(ncol(x) + 1)]
    b[is.na(b)] <- 0
    bootstrap_parts[draw] <- sum((colSums(x[l == 1, ] * w[l == 1]) / sum(w[l == 1]) -
                                  colSums(x[l == 0, ] * w[l == 0]) / sum(w[l == 0])) * b)
  }

  composition <- bind_rows(composition,
                           tibble(indicator        = one_indicator,
                                  total_change     = total_change,
                                  composition_part = composition_part,
                                  lower_95         = quantile(bootstrap_parts, 0.025),
                                  upper_95         = quantile(bootstrap_parts, 0.975),
                                  within_groups    = total_change - composition_part))
}

composition <- composition %>%
  mutate(indicator = factor(indicator, levels = c(ten_values, four_groups)))

cat("\nFIGURE 2. Change in ratings 2013 -> January 2022 and the part due to composition (points)\n")
print(as.data.frame(composition), digits = 2, row.names = FALSE)
cat("Largest composition part among the 14 indicators (text and Table 3, H2):",
    round(max(abs(composition$composition_part)), 3), "\n")
write_csv(composition, "results/figure_2_composition.csv")

figure_2 <- composition %>%
  filter(indicator %in% ten_values) %>%
  ggplot(aes(y = fct_rev(indicator))) +
  geom_vline(xintercept = 0, colour = "grey60") +
  geom_col(aes(x = total_change), fill = "grey75", width = 0.6) +
  geom_linerange(aes(xmin = lower_95, xmax = upper_95), colour = "steelblue4") +
  geom_point(aes(x = composition_part), colour = "steelblue4", size = 2.5) +
  labs(title = "Figure 2. Change in ratings, July 2013 to January 2022 (grey),\nand the part due to the composition of the sample (blue, 95% interval)",
       x = "Points on the 1-6 scale", y = NULL) +
  theme_minimal()

ggsave("results/figure_2_composition.png", figure_2, width = 7.5, height = 5, dpi = 200, bg = "white")


# ------------------------------------------------------------------------------
# 9  FIGURE 3  MEAN RATINGS OF THE FOUR VALUE GROUPS BY YEAR OF BIRTH
#    (paper: section "What is the driver of change?", paragraph on generations)
# ------------------------------------------------------------------------------

# 9.1 Means by birth cohort and round
cohort_means <- scores %>%
  filter(kind == "group", common_territory, complete_profile, valid_items >= 16) %>%
  group_by(indicator, cohort, year) %>%
  summarise(n = n(), average = weighted.mean(rating, weight), .groups = "drop")

cat("\nFIGURE 3. Mean ratings of the four value groups by birth cohort and round\n")
print(as.data.frame(cohort_means %>%
                      pivot_wider(id_cols = c(indicator, cohort), names_from = year, values_from = average) %>%
                      mutate(change_2013_2022 = `2022` - `2013`)),
      digits = 3, row.names = FALSE)
cat("Smallest cohort group (caption of Figure 3):", min(cohort_means$n), "respondents\n")
write_csv(cohort_means, "results/figure_3_cohort_means.csv")

figure_3 <- ggplot(cohort_means, aes(year, average, colour = cohort)) +
  geom_line() +
  geom_point() +
  facet_wrap(~ indicator) +
  scale_x_continuous(breaks = c(2013, 2022, 2024)) +
  labs(title = "Figure 3. Mean ratings of the four value groups by year of birth",
       x = NULL, y = "Mean rating (1-6)", colour = "Born") +
  theme_minimal()

ggsave("results/figure_3_cohorts.png", figure_3, width = 8, height = 6, dpi = 200, bg = "white")

# 9.2 Text: in how many of the five cohorts the rating rose and in how many it fell,
#     2013 -> January 2022
cohort_changes <- cohort_means %>%
  pivot_wider(id_cols = c(indicator, cohort), names_from = year, values_from = average) %>%
  mutate(change_2013_2022 = `2022` - `2013`) %>%
  group_by(indicator) %>%
  summarise(cohorts_where_rating_rose = sum(change_2013_2022 > 0),
            cohorts_where_rating_fell = sum(change_2013_2022 < 0))

cat("\nTEXT. Number of the five birth cohorts in which the rating rose or fell, 2013 -> January 2022\n")
print(as.data.frame(cohort_changes), row.names = FALSE)
write_csv(cohort_changes, "results/text_cohort_changes.csv")


# ------------------------------------------------------------------------------
# 10  FIGURE 4  CHANGE IN THE PRIORITY OF THE FOUR VALUE GROUPS BY MACRO-REGION,
#     JULY 2013 -> JANUARY 2022
#     (paper: section "Is the change the same across regions?")
# ------------------------------------------------------------------------------

# 10.1 Text: number of oblasts in each macro-region
cat("\nTEXT. Number of oblasts in each macro-region (23 oblasts surveyed in all three rounds)\n")
print(as.data.frame(respondents %>%
                      filter(common_territory) %>%
                      group_by(macro_region) %>%
                      summarise(oblasts = n_distinct(oblast))), row.names = FALSE)

# 10.2 Text: mean rating of all 21 portraits by macro-region, 2013 and January 2022
#      (respondents of Table 2)
all_portraits_by_region <- own_ratings %>%
  left_join(respondents %>% select(person, year, weight, common_territory, macro_region), by = "person") %>%
  filter(common_territory, valid_items >= 16, year %in% c(2013, 2022)) %>%
  group_by(macro_region, year) %>%
  summarise(average     = weighted.mean(own_mean, weight),
            variance    = sum(weight * (own_mean - average)^2) / sum(weight),
            effective_n = sum(weight)^2 / sum(weight^2),
            .groups = "drop") %>%
  mutate(se_squared = variance / effective_n) %>%
  pivot_wider(id_cols = macro_region, names_from = year, values_from = c(average, se_squared)) %>%
  mutate(change  = average_2022 - average_2013,
         p_value = 2 * pnorm(-abs(change / sqrt(se_squared_2013 + se_squared_2022)))) %>%
  select(macro_region, average_2013, average_2022, change, p_value)

cat("\nTEXT. Mean rating of all 21 portraits by macro-region, 2013 and January 2022\n")
print(as.data.frame(all_portraits_by_region), digits = 3, row.names = FALSE)

# 10.3 Figure 4: change in priority by macro-region
regions <- scores %>%
  filter(common_territory, valid_items >= 16, year %in% c(2013, 2022)) %>%
  group_by(indicator, kind, macro_region, year) %>%
  summarise(average     = weighted.mean(priority, weight),
            variance    = sum(weight * (priority - average)^2) / sum(weight),
            effective_n = sum(weight)^2 / sum(weight^2),
            .groups = "drop") %>%
  mutate(se_squared = variance / effective_n) %>%
  pivot_wider(id_cols = c(indicator, kind, macro_region), names_from = year,
              values_from = c(average, se_squared)) %>%
  mutate(change   = average_2022 - average_2013,
         se       = sqrt(se_squared_2013 + se_squared_2022),
         lower_95 = change - 1.96 * se,
         upper_95 = change + 1.96 * se,
         p_value  = 2 * pnorm(-abs(change / se))) %>%
  select(indicator, kind, macro_region, change, lower_95, upper_95, p_value)

cat("\nFIGURE 4. Change in the priority of the four value groups, 2013 -> January 2022, by macro-region (points)\n")
print(as.data.frame(regions %>% filter(kind == "group") %>% select(-kind)), digits = 2, row.names = FALSE)
write_csv(regions, "results/figure_4_regions.csv")

figure_4 <- regions %>%
  filter(kind == "group") %>%
  ggplot(aes(change, fct_rev(macro_region))) +
  geom_vline(xintercept = 0, colour = "grey60") +
  geom_linerange(aes(xmin = lower_95, xmax = upper_95)) +
  geom_point(size = 2.5) +
  facet_wrap(~ indicator) +
  labs(title = "Figure 4. Change in the priority of the four value groups,\nJuly 2013 to January 2022, by macro-region",
       x = "Change in priority (points), with 95% interval", y = NULL) +
  theme_minimal()

ggsave("results/figure_4_regions.png", figure_4, width = 8, height = 6, dpi = 200, bg = "white")

cat("\nDone. Tables and figures are in the folder results/\n")
