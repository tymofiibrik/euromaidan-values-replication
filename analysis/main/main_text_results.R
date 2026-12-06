# Results reported in the main text of working version 3 (28 November 2026), computed independently in R.
# Python twin: code/main_text_results.py (it writes output/main_text/*.csv; this script writes output/main_text_R/*.csv
# and prints the largest difference between the two for every table).
#
# Only base R is used, so the script runs in any R installation (no packages to install).
# How to run:  open this file in RStudio, set the working directory to the folder that contains `data/` and `code/`
#              (Session > Set Working Directory > Choose Directory), and press Source;
#              or from a terminal in that folder:  Rscript code/main_text_results.R [number of bootstrap draws, default 200]
#
# Data (both shipped):
#   data/values_harmonized_2013_2022_2024.csv  ESS rounds 6 (2013), 10 (January 2022) and 11 (2024), Ukraine, one row per respondent
#   data/ua_pvq_items_r2_r5.csv                the 21 value items of ESS rounds 2-5 (2005-2011), Ukraine
#   output/value_map_ca_means.csv              mean ratings of the ten values in every ESS country and round (for the value map)
#
# Two scales, both in points of the answer scale of the 21 portraits (reversed: 1 = not like me at all, 6 = very much like me):
#   rating   = mean of the items of a value; a value group is the mean of its values
#   priority = rating minus the respondent's own mean rating of all 21 portraits (columns v_* and ho_* of the data file)

if (!l10n_info()[["UTF-8"]]) invisible(suppressWarnings(Sys.setlocale("LC_ALL", "en_US.UTF-8")))   # the data contain Ukrainian labels
args  <- commandArgs(trailingOnly = TRUE)
NBOOT <- if (length(args) >= 1) as.integer(args[1]) else 200
OUT   <- "output/main_text_R"; dir.create(OUT, recursive = TRUE, showWarnings = FALSE)
PYOUT <- "output/main_text"

ITEMS <- list(security = c("impsafe", "ipstrgv"), conformity = c("ipfrule", "ipbhprp"), tradition = c("ipmodst", "imptrad"),
              benevolence = c("iphlppl", "iplylfr"), universalism = c("ipeqopt", "ipudrst", "impenv"), selfdirection = c("ipcrtiv", "impfree"),
              stimulation = c("impdiff", "ipadvnt"), hedonism = c("ipgdtim", "impfun"), achievement = c("ipshabt", "ipsuces"), power = c("imprich", "iprspot"))
GROUPS <- list(conservation = c("security", "conformity", "tradition"), openness = c("selfdirection", "stimulation", "hedonism"),
               selftransc = c("benevolence", "universalism"), selfenh = c("achievement", "power"))
V <- names(ITEMS); G <- names(GROUPS); IND <- c(V, G); ALLIT <- unlist(ITEMS, use.names = FALSE)
COL <- list(rating = setNames(paste0("r_", IND), IND), priority = setNames(c(paste0("v_", V), paste0("ho_", G)), IND))
MACRO  <- c("Захід" = "West", "Центр" = "Centre", "Південь" = "South", "Схід" = "East")
COHORT <- c("до 1950" = "before 1950", "1950–64" = "1950-64", "1965–79" = "1965-79", "1980–94" = "1980-94", "1995+" = "1995 and later")

# ---------------------------------------------------------------- helpers
ratings <- function(df, minvalid) {
  x <- sapply(df[, ALLIT], function(z) suppressWarnings(as.numeric(z)))
  x[is.na(x) | x < 1 | x > 6] <- NA
  R <- 7 - x                                             # reversed: 6 = very much like me
  ok <- rowSums(!is.na(R)) >= minvalid
  o <- as.data.frame(sapply(ITEMS, function(its) { m <- rowMeans(R[, its, drop = FALSE], na.rm = TRUE); m[is.nan(m) | !ok] <- NA; m }))
  names(o) <- paste0("r_", V)
  for (g in G) { m <- rowMeans(o[, paste0("r_", GROUPS[[g]]), drop = FALSE]); o[[paste0("r_", g)]] <- m }   # missing if a value of the group is missing
  o
}
wstat <- function(y, w) {                                # weighted mean, weighted variance, Kish's effective n
  k <- !is.na(y) & !is.na(w); y <- y[k]; w <- w[k]
  m <- sum(w * y) / sum(w)
  c(m = m, v = sum(w * (y - m)^2) / sum(w), neff = sum(w)^2 / sum(w^2), n = length(y))
}
change <- function(yA, wA, yB, wB) {                     # difference of two weighted means, weight-only standard error
  a <- wstat(yA, wA); b <- wstat(yB, wB); d <- b[["m"]] - a[["m"]]; se <- sqrt(a[["v"]] / a[["neff"]] + b[["v"]] / b[["neff"]])
  c(mean_a = a[["m"]], mean_b = b[["m"]], diff = d, pct = 100 * d / a[["m"]], se = se, lo = d - 1.96 * se, hi = d + 1.96 * se,
    p = 2 * pnorm(-abs(d / se)), n_a = a[["n"]], n_b = b[["n"]])
}
compare <- function(mine, file, keys, cols) {            # largest absolute difference from the Python table
  f <- file.path(PYOUT, file)
  if (!file.exists(f)) { cat("   (", file, ": Python table not found, no comparison )\n"); return(invisible(NA)) }
  py <- read.csv(f, encoding = "UTF-8", stringsAsFactors = FALSE, check.names = FALSE)
  m <- merge(mine, py, by = keys, suffixes = c("", ".py"))
  stopifnot(nrow(m) == nrow(mine))
  d <- max(sapply(cols, function(cc) max(abs(m[[cc]] - m[[paste0(cc, ".py")]]), na.rm = TRUE)))
  cat(sprintf("   %-28s rows %3d   largest |R - Python| = %.2e\n", file, nrow(m), d)); invisible(d)
}

# ---------------------------------------------------------------- data
H <- read.csv("data/values_harmonized_2013_2022_2024.csv", encoding = "UTF-8", stringsAsFactors = FALSE, na.strings = c("", "NA"))
H$common23 <- as.logical(H$common23)
H <- cbind(H, ratings(H, 16))
x_ <- sapply(H[, ALLIT], function(z) suppressWarnings(as.numeric(z))); x_[is.na(x_) | x_ < 1 | x_ > 6] <- NA
H$mrat17 <- ifelse(rowSums(!is.na(x_)) >= 17, H$mrat, NA)   # mean rating of all 21 portraits, for the respondents of Table 2 (at least 16 valid items)
H$w_any <- H$w_official                                  # the weight released with each round (Appendix D)
for (i in IND) stopifnot(all(is.na(H[[COL$rating[[i]]]]) == is.na(H[[COL$priority[[i]]]])))

# ---------------------------------------------------------------- Table 1: 2005-2013, all territory surveyed
U  <- read.csv("data/ua_pvq_items_r2_r5.csv"); U <- cbind(U, ratings(U, 16))
R6 <- H[H$wave == "R6", ]; R6r <- ratings(R6, 16); R6r$pspwght <- R6$pspwght; R6r$essround <- 6
E  <- rbind(U[, c("essround", "pspwght", paste0("r_", V))], R6r[, c("essround", "pspwght", paste0("r_", V))])
YEAR <- c("2" = 2005, "3" = 2006, "4" = 2009, "5" = 2011, "6" = 2013)
T1 <- do.call(rbind, lapply(V, function(v) {
  means <- sapply(names(YEAR), function(k) wstat(E[E$essround == as.integer(k), paste0("r_", v)], E$pspwght[E$essround == as.integer(k)])[["m"]])
  a <- E[E$essround == 2, ]; b <- E[E$essround == 6, ]; ch <- change(a[[paste0("r_", v)]], a$pspwght, b[[paste0("r_", v)]], b$pspwght)
  data.frame(value = v, mean_2005 = means[["2"]], mean_2006 = means[["3"]], mean_2009 = means[["4"]], mean_2011 = means[["5"]], mean_2013 = means[["6"]],
             diff_2005_2013 = ch[["diff"]], pct_2005_2013 = ch[["pct"]], se = ch[["se"]], lo = ch[["lo"]], hi = ch[["hi"]], p = ch[["p"]], n_2005 = ch[["n_a"]], n_2013 = ch[["n_b"]])
}))
write.csv(T1, file.path(OUT, "table1_2005_2013.csv"), row.names = FALSE)
cat("\nTABLE 1. Ratings of the ten values in Ukraine, 2005 and 2013 (all territory surveyed; scale 1-6)\n")
print(data.frame(value = T1$value, round(T1[, c("mean_2005", "mean_2013", "diff_2005_2013", "pct_2005_2013", "p")], 3)), row.names = FALSE)

# ---------------------------------------------------------------- Table 2: 2013, January 2022, 2024, 23 common oblasts
C <- H[H$common23, ]; W <- list(R6 = C[C$wave == "R6", ], R10 = C[C$wave == "R10", ], R11 = C[C$wave == "R11", ])
TR <- list(c("R6", "R10", "1322"), c("R10", "R11", "2224"), c("R6", "R11", "1324"))
T2 <- do.call(rbind, lapply(IND, function(i) {
  r <- data.frame(indicator = i, kind = if (i %in% V) "value" else "group")
  for (t in TR) {
    a <- W[[t[1]]]; b <- W[[t[2]]]; lab <- t[3]
    ch <- change(a[[COL$rating[[i]]]], a$w_any, b[[COL$rating[[i]]]], b$w_any); k <- change(a[[COL$priority[[i]]]], a$w_any, b[[COL$priority[[i]]]], b$w_any)
    if (lab == "1322") { r$mean_2013 <- ch[["mean_a"]]; r$mean_2022 <- ch[["mean_b"]]; r$n_2013 <- ch[["n_a"]]; r$n_2022 <- ch[["n_b"]] }
    if (lab == "2224") { r$mean_2024 <- ch[["mean_b"]]; r$n_2024 <- ch[["n_b"]] }
    r[[paste0("diff_", lab)]] <- ch[["diff"]]; r[[paste0("pct_", lab)]] <- ch[["pct"]]; r[[paste0("lo_", lab)]] <- ch[["lo"]]; r[[paste0("hi_", lab)]] <- ch[["hi"]]
    r[[paste0("p_", lab)]] <- ch[["p"]]; r[[paste0("centred_diff_", lab)]] <- k[["diff"]]; r[[paste0("centred_p_", lab)]] <- k[["p"]]
  }
  r
}))
write.csv(T2, file.path(OUT, "table2_2013_2022_2024.csv"), row.names = FALSE)
cat("\nTABLE 2. Ratings in 2013, January 2022 and 2024 (23 common oblasts): change in points and per cent; change in priorities\n")
print(data.frame(indicator = T2$indicator, round(T2[, c("mean_2013", "mean_2022", "mean_2024", "diff_1322", "pct_1322", "p_1322", "diff_2224", "pct_2224", "p_2224",
                                                        "centred_diff_1322", "centred_p_1322", "centred_diff_2224", "centred_p_2224")], 3)), row.names = FALSE)
cat(sprintf("\nRatings that changed (p < 0.05): %d of 14 in 2013-2022, %d of 14 in 2022-2024.  Priorities: %d and %d of 14.\n",
            sum(T2$p_1322 < .05), sum(T2$p_2224 < .05), sum(T2$centred_p_1322 < .05), sum(T2$centred_p_2224 < .05)))

# ---------------------------------------------------------------- analysis sample for cohorts and composition (as code/composition.py: prep)
D <- C
D$agecat <- as.character(cut(D$age, c(14, 24, 34, 44, 54, 64, 120), labels = c("15–24", "25–34", "35–44", "45–54", "55–64", "65+")))
inc <- D$inc_dec
D$inccat <- ifelse(is.na(inc), "н/д", ifelse(inc <= 1, "1", ifelse(inc == 2, "2", ifelse(inc == 3, "3", ifelse(inc == 4, "4", ifelse(inc <= 6, "5–6", "7–10"))))))
D$marcat <- ifelse(!is.na(D$marsts) & D$marsts == 1, "одружений/а", ifelse(!is.na(D$marsts) & D$marsts %in% c(4, 5, 6), "неодружений/а", "н/д (партнер у дом-ві)"))
D$emp <- ifelse(is.na(D$employed), 0, as.numeric(D$employed)); D$fem <- as.numeric(D$female)
D <- D[!is.na(D$age) & !is.na(D$fem) & !is.na(D$edu3) & !is.na(D$domicil3) & !is.na(D$macro) & !is.na(D$w_any), ]
D$agecat <- relevel(factor(D$agecat), ref = "35–44"); D$edu3f <- relevel(factor(D$edu3), ref = "середня і нижче"); D$inccat <- relevel(factor(D$inccat), ref = "3")
D$domf <- relevel(factor(D$domicil3), ref = "мале місто"); D$macrof <- relevel(factor(D$macro), ref = "Центр"); D$marcat <- relevel(factor(D$marcat), ref = "неодружений/а")

# ---------------------------------------------------------------- cohorts
YR <- c(R6 = 2013, R10 = 2022, R11 = 2024)
CM <- do.call(rbind, lapply(names(COL), function(sc) do.call(rbind, lapply(names(YR), function(wv) do.call(rbind, lapply(names(COHORT), function(co) {
  g <- D[D$wave == wv & !is.na(D$cohort) & D$cohort == co, ]
  r <- data.frame(scale = sc, wave = wv, year = YR[[wv]], cohort = COHORT[[co]], n = sum(!is.na(g$r_power)))
  for (i in G) r[[i]] <- wstat(g[[COL[[sc]][[i]]]], g$w_any)[["m"]]
  r
}))))))
write.csv(CM, file.path(OUT, "cohort_means.csv"), row.names = FALSE)
cohort_decomp <- function(d, y, a, b, minn = 20) {       # Firebaugh (1989): change within cohorts + cohort replacement
  dd <- d[!is.na(d[[y]]) & !is.na(d$cohort), ]; A <- dd[dd$wave == a, ]; B <- dd[dd$wave == b, ]
  mA <- wstat(A[[y]], A$w_any)[["m"]]; mB <- wstat(B[[y]], B$w_any)[["m"]]; intra <- 0; repl <- 0; nc <- 0; same <- 0
  for (co in sort(unique(c(A$cohort, B$cohort)))) {
    ga <- A[A$cohort == co, ]; gb <- B[B$cohort == co, ]
    pA <- sum(ga$w_any) / sum(A$w_any); pB <- sum(gb$w_any) / sum(B$w_any)
    yA <- if (nrow(ga) >= minn) wstat(ga[[y]], ga$w_any)[["m"]] else NA; yB <- if (nrow(gb) >= minn) wstat(gb[[y]], gb$w_any)[["m"]] else NA
    yAt <- if (!is.na(yA)) yA else yB; yBt <- if (!is.na(yB)) yB else yAt
    intra <- intra + pB * (yBt - yAt); repl <- repl + (yAt - mA) * (pB - pA)
    if (!is.na(yA) & !is.na(yB)) { nc <- nc + 1; same <- same + (sign(yB - yA) == sign(mB - mA)) }
  }
  c(total = mB - mA, within_cohort = intra, replacement = repl, share_within = intra / (mB - mA), n_cohorts = nc, n_cohorts_same_sign = same)
}
TR2 <- list(c("R6", "R10", "2013-2022"), c("R10", "R11", "2022-2024"))
CD <- do.call(rbind, lapply(names(COL), function(sc) do.call(rbind, lapply(TR2, function(t) do.call(rbind, lapply(IND, function(i)
  data.frame(scale = sc, transition = t[3], indicator = i, t(cohort_decomp(D, COL[[sc]][[i]], t[1], t[2])))))))))
write.csv(CD, file.path(OUT, "cohort_decomposition.csv"), row.names = FALSE)
cat("\nCOHORTS. Change 2013-2022 within birth cohorts and through cohort replacement (priorities, points)\n")
print(data.frame(indicator = IND, round(CD[CD$scale == "priority" & CD$transition == "2013-2022", c("total", "within_cohort", "replacement", "n_cohorts_same_sign")], 3)), row.names = FALSE)

# ---------------------------------------------------------------- composition: Kitagawa-Oaxaca-Blinder, two-fold, pooled coefficients
FORM <- ~ agecat + fem + edu3f + inccat + domf + macrof + emp + marcat
kob_once <- function(XA, yA, wA, XB, yB, wB) {
  Xp <- cbind(rbind(XA, XB), late = c(rep(0, length(yA)), rep(1, length(yB))))
  bP <- lm.wfit(Xp, c(yA, yB), c(wA, wB))$coefficients[seq_len(ncol(XA))]
  xA <- colSums(XA * wA) / sum(wA); xB <- colSums(XB * wB) / sum(wB)
  total <- sum(wB * yB) / sum(wB) - sum(wA * yA) / sum(wA); E2 <- sum((xB - xA) * bP)
  c(total = total, composition = E2, within_groups = total - E2)
}
kob <- function(d, y, a, b, nboot, seed) {
  dd <- d[!is.na(d[[y]]) & d$wave %in% c(a, b), ]; X <- model.matrix(FORM, dd); isA <- dd$wave == a
  XA <- X[isA, , drop = FALSE]; XB <- X[!isA, , drop = FALSE]; yA <- dd[[y]][isA]; yB <- dd[[y]][!isA]; wA <- dd$w_any[isA]; wB <- dd$w_any[!isA]
  est <- kob_once(XA, yA, wA, XB, yB, wB); lo <- hi <- c(NA, NA, NA)
  if (nboot > 0) {
    set.seed(seed)
    bo <- replicate(nboot, { ia <- sample.int(length(yA), replace = TRUE); ib <- sample.int(length(yB), replace = TRUE)
                             kob_once(XA[ia, , drop = FALSE], yA[ia], wA[ia], XB[ib, , drop = FALSE], yB[ib], wB[ib]) })
    lo <- apply(bo, 1, quantile, 0.025, na.rm = TRUE); hi <- apply(bo, 1, quantile, 0.975, na.rm = TRUE)
  }
  data.frame(n_a = length(yA), n_b = length(yB), total = est[["total"]], composition = est[["composition"]], composition_lo_R = lo[[2]], composition_hi_R = hi[[2]], within_groups = est[["within_groups"]])
}
KB <- do.call(rbind, lapply(names(COL), function(sc) do.call(rbind, lapply(seq_along(IND), function(j)
  data.frame(scale = sc, transition = "2013-2022", indicator = IND[j], kob(D, COL[[sc]][[IND[j]]], "R6", "R10", NBOOT, 100 + j))))))
write.csv(KB, file.path(OUT, "composition_kob.csv"), row.names = FALSE)
cat(sprintf("\nCOMPOSITION. Change 2013-2022 and the part due to the changed make-up of the sample (priorities, points; %d bootstrap draws)\n", NBOOT))
print(data.frame(indicator = IND, round(KB[KB$scale == "priority", c("total", "composition", "composition_lo_R", "composition_hi_R", "within_groups")], 3)), row.names = FALSE)

# ---------------------------------------------------------------- regions, 2013 -> January 2022
RG <- do.call(rbind, lapply(names(COL), function(sc) do.call(rbind, lapply(names(MACRO), function(mk) do.call(rbind, lapply(IND, function(i) {
  a <- W$R6[W$R6$macro == mk, ]; b <- W$R10[W$R10$macro == mk, ]; ch <- change(a[[COL[[sc]][[i]]]], a$w_any, b[[COL[[sc]][[i]]]], b$w_any)
  data.frame(scale = sc, macro = MACRO[[mk]], indicator = i, t(ch[c("mean_a", "mean_b", "diff", "pct", "lo", "hi", "p", "n_a", "n_b")]))
}))))))
write.csv(RG, file.path(OUT, "regions_change.csv"), row.names = FALSE)
wald_interaction <- function(sc, i) {                     # H0: the 2013-2022 change is the same in the four macro-regions
  y <- COL[[sc]][[i]]; d <- C[C$wave %in% c("R6", "R10") & !is.na(C[[y]]) & !is.na(C$macro), ]
  late <- as.numeric(d$wave == "R10"); m <- sapply(c("Захід", "Південь", "Схід"), function(k) as.numeric(d$macro == k))   # reference: Centre
  X <- cbind(1, late, m, late * m); yy <- d[[y]]; w <- d$w_any; n <- nrow(X); k <- ncol(X)
  bread <- solve(t(X) %*% (X * w)); beta <- bread %*% (t(X) %*% (w * yy)); u <- X * as.vector(w * (yy - X %*% beta))
  Rm <- matrix(0, 3, k); Rm[1, 6] <- Rm[2, 7] <- Rm[3, 8] <- 1; b <- Rm %*% beta
  V_hc1 <- bread %*% crossprod(u) %*% bread * n / (n - k)
  S <- rowsum(u, d$oblast); Gc <- nrow(S); V_cl <- bread %*% crossprod(S) %*% bread * Gc / (Gc - 1) * (n - 1) / (n - k)
  w1 <- as.numeric(t(b) %*% solve(Rm %*% V_hc1 %*% t(Rm), b)); w2 <- as.numeric(t(b) %*% solve(Rm %*% V_cl %*% t(Rm), b))
  data.frame(scale = sc, indicator = i, n = n, n_oblasts = Gc, wald_hc1 = w1, p_hc1 = pchisq(w1, 3, lower.tail = FALSE), wald_cluster = w2, p_cluster = pchisq(w2, 3, lower.tail = FALSE))
}
RI <- do.call(rbind, lapply(names(COL), function(sc) do.call(rbind, lapply(IND, function(i) wald_interaction(sc, i)))))
write.csv(RI, file.path(OUT, "regions_interaction.csv"), row.names = FALSE)
MRR <- do.call(rbind, lapply(names(MACRO), function(mk) {
  a <- W$R6[W$R6$macro == mk, ]; b <- W$R10[W$R10$macro == mk, ]; ch <- change(a$mrat17, a$w_any, b$mrat17, b$w_any)
  data.frame(macro = MACRO[[mk]], oblasts = length(unique(c(a$oblast, b$oblast))), mean_2013 = ch[["mean_a"]], mean_2022 = ch[["mean_b"]], diff = ch[["diff"]], lo = ch[["lo"]], hi = ch[["hi"]], p = ch[["p"]])
}))
write.csv(MRR, file.path(OUT, "mean_rating_by_region.csv"), row.names = FALSE)
cat("\nREGIONS. Change in priorities 2013-2022 by macro-region (points)\n")
x <- RG[RG$scale == "priority", ]; print(round(sapply(MACRO, function(m) setNames(x$diff[x$macro == m], x$indicator[x$macro == m])), 2))
cat("\nTests of equal change in the four macro-regions (priorities): p-values, standard errors clustered by oblast / not clustered (HC1)\n")
print(data.frame(indicator = IND, round(RI[RI$scale == "priority", c("p_cluster", "p_hc1")], 3)), row.names = FALSE)
cat("\nMean rating of all 21 portraits by macro-region, 2013 and January 2022\n"); print(data.frame(macro = MRR$macro, oblasts = MRR$oblasts, round(MRR[, c("mean_2013", "mean_2022", "diff", "p")], 3)), row.names = FALSE)
cat("\nOblasts in each macro-region (23 common oblasts):\n"); for (mk in names(MACRO)) cat("  ", MACRO[[mk]], ":", paste(sort(unique(C$oblast[C$macro == mk])), collapse = ", "), "\n")

# ---------------------------------------------------------------- value map (Figure 1): correspondence analysis written out with svd
if (file.exists("output/value_map_ca_means.csv")) {
  M  <- read.csv("output/value_map_ca_means.csv", check.names = FALSE); VV <- setdiff(names(M), c("cntry", "round")); N <- as.matrix(M[, VV])
  P  <- N / sum(N); r <- rowSums(P); cc <- colSums(P); sv <- svd((P - r %o% cc) / sqrt(r %o% cc))
  Gam <- (sv$v / sqrt(cc))[, 1:2]; Gp <- (sv$v %*% diag(sv$d) / sqrt(cc))[, 1:2]
  sg <- c(sign(Gp[VV == "v_hedonism", 1]), sign(Gp[VV == "v_power", 2])); Gam <- sweep(Gam, 2, sg, `*`)      # hedonism on the right, power at the top
  Fr <- (N / rowSums(N)) %*% Gam; MAP <- data.frame(cntry = M$cntry, round = M$round, x = Fr[, 1], y = Fr[, 2])
  write.csv(MAP, file.path(OUT, "value_map_coordinates.csv"), row.names = FALSE)
  ua <- MAP[MAP$cntry == "UA", ]; ua <- ua[order(ua$round), ]; ua$year <- c("2" = 2005, "3" = 2006, "4" = 2009, "5" = 2011, "6" = 2013, "10" = 2022, "11" = 2024)[as.character(ua$round)]
  cat("\nVALUE MAP. Ukraine's coordinates (share of inertia of the two dimensions:", round((sv$d^2 / sum(sv$d^2))[1:2], 3), ")\n"); print(data.frame(year = ua$year, round(ua[, c("x", "y")], 4)), row.names = FALSE)
  ok <- try({
    png(file.path(OUT, "value_map_R.png"), width = 1800, height = 1300, res = 200)
    oth <- MAP[MAP$round == 11 & MAP$cntry != "UA", ]
    plot(oth$x, oth$y, pch = 16, col = "grey60", xlim = c(-0.1, 0.1), ylim = c(-0.07, 0.07), xlab = "Conservation  <-->  Openness to change", ylab = "Care for others  <-->  Self-enhancement",
         main = "Ukraine on the value map of Europe, 2005-2024 (other countries: 2023-24)")
    text(oth$x, oth$y, oth$cntry, pos = 3, cex = 0.6, col = "grey40"); abline(h = 0, v = 0, col = "grey85")
    lines(ua$x, ua$y, col = "firebrick", lwd = 2); points(ua$x, ua$y, pch = 16, col = "firebrick"); text(ua$x, ua$y, ua$year, pos = 2, cex = 0.7, col = "firebrick")
    dev.off()
  }, silent = TRUE)
  if (file.exists("output/value_map_ca_all_rounds.csv")) {
    py <- read.csv("output/value_map_ca_all_rounds.csv"); cat(sprintf("   value map coordinates        rows %3d   largest |R - Python| = %.2e\n", nrow(py), max(abs(Fr[, 1] - py$ca_x), abs(Fr[, 2] - py$ca_y))))
  }
}

# ---------------------------------------------------------------- comparison with the Python tables
cat("\nCOMPARISON WITH PYTHON (output/main_text/)\n")
d <- c(compare(T1, "table1_2005_2013.csv", "value", c("mean_2005", "mean_2013", "diff_2005_2013", "pct_2005_2013", "p")),
       compare(T2, "table2_2013_2022_2024.csv", "indicator", c("mean_2013", "mean_2022", "mean_2024", "diff_1322", "pct_1322", "p_1322", "diff_2224", "pct_2224", "p_2224", "centred_diff_1322", "centred_p_1322", "centred_diff_2224", "centred_p_2224")),
       compare(CM, "cohort_means.csv", c("scale", "wave", "cohort"), G),
       compare(CD, "cohort_decomposition.csv", c("scale", "transition", "indicator"), c("total", "within_cohort", "replacement")),
       compare(KB, "composition_kob.csv", c("scale", "transition", "indicator"), c("total", "composition", "within_groups")),
       compare(RG, "regions_change.csv", c("scale", "macro", "indicator"), c("diff", "lo", "hi", "p")),
       compare(RI, "regions_interaction.csv", c("scale", "indicator"), c("wald_hc1", "p_hc1", "wald_cluster", "p_cluster")),
       compare(MRR, "mean_rating_by_region.csv", "macro", c("mean_2013", "mean_2022", "diff", "p")))
if (!any(is.na(d))) { writeLines(sprintf("largest absolute difference between R and Python over all tables: %.3e", max(d)), file.path(OUT, "r_python_match.txt")); stopifnot(max(d) < 1e-6) }
cat("\nBootstrap intervals of the composition part are computed with R's own random draws and differ slightly from the Python ones reported in the paper.\nTables written to", OUT, "\n")
