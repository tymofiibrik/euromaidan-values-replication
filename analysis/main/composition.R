# -*- coding: utf-8 -*-
# Composition direction: reconciling point estimates of the Oaxaca–Blinder decomposition (threefold, twofold
# with pooled coefficients), DFL reweighting and cohort decomposition (Firebaugh) in Python.
# Manual implementation via lm()/glm() — oaxaca/survey packages unavailable in the environment.
suppressPackageStartupMessages({library(data.table)})
args <- commandArgs(trailingOnly = TRUE)
infile  <- if (length(args) >= 1) args[1] else "values_harmonized_2013_2022_2024.csv"
outdir  <- if (length(args) >= 2) args[2] else "handoff"
dir.create(outdir, showWarnings = FALSE)

df <- fread(infile, encoding = "UTF-8", na.strings = c("", "NA"))
d  <- df[common23 == TRUE]
d[, agecat := cut(age, c(14, 24, 34, 44, 54, 64, 120),
                  labels = c("15–24","25–34","35–44","45–54","55–64","65+"), right = TRUE)]
d[, inccat := fifelse(is.na(inc_dec), "н/д",
              fifelse(inc_dec <= 1, "1", fifelse(inc_dec == 2, "2", fifelse(inc_dec == 3, "3",
              fifelse(inc_dec == 4, "4", fifelse(inc_dec <= 6, "5–6", "7–10"))))))]
d[, marcat := fifelse(!is.na(marsts) & marsts == 1, "одружений/а",
              fifelse(!is.na(marsts) & marsts %in% c(4,5,6), "неодружений/а", "н/д (партнер у дом-ві)"))]
d[, emp := fifelse(is.na(employed), 0, employed)]
d[, fem := as.numeric(female)]
d <- d[!is.na(age) & !is.na(fem) & !is.na(edu3) & !is.na(domicil3) & !is.na(macro) & !is.na(w_any)]
d[, w_unw := 1]
d[, agecat := relevel(factor(agecat), ref = "35–44")]
d[, edu3 := relevel(factor(edu3), ref = "середня і нижче")]
d[, inccat := relevel(factor(inccat), ref = "3")]
d[, domicil3 := relevel(factor(domicil3), ref = "мале місто")]
d[, macro := relevel(factor(macro), ref = "Центр")]
d[, marcat := relevel(factor(marcat), ref = "неодружений/а")]

VALS <- c("v_conformity","v_tradition","v_security","v_benevolence","v_universalism",
          "v_selfdirection","v_stimulation","v_hedonism","v_achievement","v_power",
          "ho_conservation","ho_openness","ho_selftransc","ho_selfenh")
ATTS <- c("euftf","trstep","trstun","trstprl","trstplc","stfdem","ppltrst","rlgdgr")
OUT  <- c(VALS, ATTS)
RHS  <- "agecat + fem + edu3 + inccat + domicil3 + macro + emp + marcat"
TR   <- list(c("R6","R10","2013→2022"), c("R10","R11","2022→2024"), c("R6","R11","2013→2024"))

kob_r <- function(dd, y, wA, wB) {
  A <- dd[wave == wA & !is.na(get(y))]; B <- dd[wave == wB & !is.na(get(y))]
  f <- as.formula(paste(y, "~", RHS))
  mA <- lm(f, data = A, weights = A$w); mB <- lm(f, data = B, weights = B$w)
  AB <- rbind(A, B); AB[, late := as.numeric(wave == wB)]
  mP <- lm(as.formula(paste(y, "~", RHS, "+ late")), data = AB, weights = AB$w)
  XA <- model.matrix(f, A); XB <- model.matrix(f, B)
  xA <- colSums(XA * A$w) / sum(A$w); xB <- colSums(XB * B$w) / sum(B$w)
  bA <- coef(mA); bB <- coef(mB); bP <- coef(mP)[names(bA)]
  dx <- xB - xA; db <- bB - bA
  total <- weighted.mean(B[[y]], B$w) - weighted.mean(A[[y]], A$w)
  data.table(outcome = y, total = total, E3 = sum(dx * bA), C3 = sum(xA * db), I3 = sum(dx * db),
             E2 = sum(dx * bP), U2 = total - sum(dx * bP),
             E2_age = sum((dx * bP)[grep("^agecat", names(bA))]),
             E2_edu3 = sum((dx * bP)[grep("^edu3", names(bA))]),
             E2_inc = sum((dx * bP)[grep("^inccat", names(bA))]))
}

dfl_r <- function(dd, wA, wB, outs) {
  AB <- dd[wave %in% c(wA, wB)]; AB[, late := as.numeric(wave == wB)]
  g <- suppressWarnings(glm(as.formula(paste("late ~", RHS)), data = AB, weights = AB$w,
                            family = quasibinomial()))
  p <- fitted(g); pB <- weighted.mean(AB$late, AB$w)
  AB[, psi := (1 - p) / p * pB / (1 - pB) * w]
  rbindlist(lapply(outs, function(y) {
    A <- AB[late == 0 & !is.na(get(y))]; B <- AB[late == 1 & !is.na(get(y))]
    mA <- weighted.mean(A[[y]], A$w); mB <- weighted.mean(B[[y]], B$w)
    mCF <- weighted.mean(B[[y]], B$psi)
    data.table(outcome = y, mean_A = mA, mean_B = mB, mean_B_cf = mCF,
               total = mB - mA, composition = mB - mCF)
  }))
}

cohort_r <- function(dd, y, wA, wB) {
  A <- dd[wave == wA & !is.na(get(y)) & !is.na(cohort)]; B <- dd[wave == wB & !is.na(get(y)) & !is.na(cohort)]
  mA <- weighted.mean(A[[y]], A$w); mB <- weighted.mean(B[[y]], B$w)
  cs <- sort(union(A$cohort, B$cohort)); intra <- 0; repl <- 0
  for (cc in cs) {
    a <- A[cohort == cc]; b <- B[cohort == cc]
    pA <- sum(a$w) / sum(A$w); pB <- sum(b$w) / sum(B$w)
    yA <- if (nrow(a) >= 20) weighted.mean(a[[y]], a$w) else NA
    yB <- if (nrow(b) >= 20) weighted.mean(b[[y]], b$w) else NA
    yAt <- if (is.na(yA)) yB else yA; yBt <- if (is.na(yB)) yAt else yB
    intra <- intra + pB * (yBt - yAt); repl <- repl + (yAt - mA) * (pB - pA)
  }
  data.table(outcome = y, total = mB - mA, intra = intra, replacement = repl)
}

res_k <- list(); res_d <- list(); res_c <- list()
for (wn in c("w_any", "w_unw")) {
  d[, w := get(wn)]
  for (tr in TR) {
    k <- rbindlist(lapply(OUT, function(y) kob_r(d, y, tr[1], tr[2])))
    k[, `:=`(transition = tr[3], weighting = fifelse(wn == "w_any", "зважено", "незважено"))]
    res_k[[length(res_k) + 1]] <- k
    if (wn == "w_any") {
      dd <- dfl_r(d, tr[1], tr[2], OUT); dd[, transition := tr[3]]
      res_d[[length(res_d) + 1]] <- dd
      cc <- rbindlist(lapply(OUT, function(y) cohort_r(d, y, tr[1], tr[2]))); cc[, transition := tr[3]]
      res_c[[length(res_c) + 1]] <- cc
    }
  }
}
fwrite(rbindlist(res_k), file.path(outdir, "kob_R.csv"))
fwrite(rbindlist(res_d), file.path(outdir, "dfl_R.csv"))
fwrite(rbindlist(res_c), file.path(outdir, "cohort_R.csv"))
cat("n analytic:", nrow(d), "\n")
