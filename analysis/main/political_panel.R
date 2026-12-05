# Cross-checking the main direct models for "Political change and the panel" (fixest + data.table; without survey/sandwich)
# Input: handoff/ess_common23.csv, handoff/liws_prepared.csv (prepared in political_panel.py / _B.py)
suppressPackageStartupMessages({library(data.table); library(fixest)})
ess  <- fread("handoff/ess_common23.csv", encoding = "UTF-8")
liws <- fread("handoff/liws_prepared.csv", encoding = "UTF-8")
ess[, wave := factor(wave, levels = c("R6","R10","R11"))]
for (v in c("edu3","oblast","macro_eff")) ess[get(v) == "", (v) := NA]
for (v in c("edu3","domicil3","macro","oblast")) liws[get(v) == "", (v) := NA]
ess[, macro_eff := factor(macro_eff, levels = c("Захід","Центр","Південь","Схід"))]
out <- list()

# --- A1. Periodization (weighted, HC1): 2*b_R10 - b_R11 = 0 ---
for (y in c("v_power","v_universalism","v_hedonism","v_benevolence","trstplc","trstun")) {
  d <- ess[!is.na(get(y)) & !is.na(w_any)]
  m <- feols(as.formula(paste(y, "~ wave")), data = d, weights = ~w_any, vcov = "hetero")
  b <- coef(m); V <- vcov(m); cvec <- c(0, 2, -1)
  est <- sum(cvec * b); se <- sqrt(as.numeric(t(cvec) %*% V %*% cvec))
  out[[paste0("period_", y)]] <- list(d1 = unname(b["waveR10"]), d2 = unname(b["waveR11"] - b["waveR10"]),
                                      diff = est, diff_se = se, diff_p = 2 * pnorm(-abs(est / se)), n = nobs(m))
}

# --- A2. Regions: authority, weighted, cluster by oblast; shift 2013->2022 in each region ---
d <- ess[!is.na(v_power) & !is.na(macro_eff) & !is.na(oblast) & !is.na(w_any)]
m <- feols(v_power ~ wave * macro_eff, data = d, weights = ~w_any, cluster = ~oblast)
b <- coef(m)
reg <- list(Захід = unname(b["waveR10"]))
for (r in c("Центр","Південь","Схід")) reg[[r]] <- unname(b["waveR10"] + b[paste0("waveR10:macro_eff", r)])
out$region_power_d1 <- reg
# joint interaction test: wave R10 × region (cluster-robust SE)
w <- wald(m, keep = "^waveR10:macro_eff", print = FALSE)
out$region_power_interaction_p_period1 <- unname(w$p)

# --- A2b. Joint tests of the wave x macro-region interaction for all ten values and both periods (cluster by oblast).
# fixest and statsmodels use different small-sample conventions for cluster-robust covariance; with 23 clusters the
# p-values differ in the second decimal, so the counts of 'significant' interactions are reported under both.
V10 <- c("v_conformity","v_tradition","v_security","v_benevolence","v_universalism","v_selfdirection","v_stimulation","v_hedonism","v_achievement","v_power")
jt <- rbindlist(lapply(V10, function(y) {
  d <- ess[!is.na(get(y)) & !is.na(macro_eff) & !is.na(oblast) & !is.na(w_any)]
  m <- feols(as.formula(paste(y, "~ wave * macro_eff")), data = d, weights = ~w_any, cluster = ~oblast)
  b <- coef(m); V <- vcov(m); G <- length(unique(d$oblast)); regs <- c("Центр","Південь","Схід")
  test <- function(R) { rb <- R %*% b; W <- as.numeric(t(rb) %*% solve(R %*% V %*% t(R)) %*% rb); q <- nrow(R)
    c(p_F = pf(W / q, q, G - 1, lower.tail = FALSE), p_chi2 = pchisq(W, q, lower.tail = FALSE)) }
  R1 <- matrix(0, 3, length(b), dimnames = list(NULL, names(b))); R2 <- R1
  for (i in 1:3) { R1[i, paste0("waveR10:macro_eff", regs[i])] <- 1
                   R2[i, paste0("waveR11:macro_eff", regs[i])] <- 1; R2[i, paste0("waveR10:macro_eff", regs[i])] <- -1 }
  t1 <- test(R1); t2 <- test(R2)
  data.table(var = y, period = c("2013→2022", "2022→2024"), p_F_R = c(t1[["p_F"]], t2[["p_F"]]), p_chi2_R = c(t1[["p_chi2"]], t2[["p_chi2"]]), n_clusters = G)
}))
fwrite(jt, "handoff/r_region_interaction.csv")

# --- A3. Strength of the power → trust-in-police link across waves (standardized; controls for age, sex, education; cluster by oblast) ---
z <- function(x) (x - mean(x, na.rm = TRUE)) / sd(x, na.rm = TRUE)
ess[, `:=`(z_trstplc = z(trstplc), z_v_power = z(v_power), age10 = age / 10)]
d <- ess[!is.na(z_trstplc) & !is.na(z_v_power) & !is.na(age10) & !is.na(female) & !is.na(edu3) & !is.na(w_any) & !is.na(oblast)]
m <- feols(z_trstplc ~ z_v_power * wave + age10 + female + edu3, data = d, weights = ~w_any, cluster = ~oblast)
b <- coef(m)
out$link_power_trstplc <- list(beta2013 = unname(b["z_v_power"]), beta2022 = unname(b["z_v_power"] + b["z_v_power:waveR10"]),
                               beta2024 = unname(b["z_v_power"] + b["z_v_power:waveR11"]), n = nobs(m))

# --- B1. Panel: within-person change in trstprl, IPW ---
p <- liws[!is.na(trstprl_w1) & !is.na(trstprl_w2) & !is.na(ipw)]
out$panel_trstprl_within <- list(delta_ipw = weighted.mean(p$trstprl_w2 - p$trstprl_w1, p$ipw), n = nrow(p),
                                 delta_unw = mean(p$trstprl_w2 - p$trstprl_w1))
p <- liws[!is.na(inst_trust_w1) & !is.na(inst_trust_w2) & !is.na(ipw)]
out$panel_inst_trust_within <- list(delta_ipw = weighted.mean(p$inst_trust_w2 - p$inst_trust_w1, p$ipw), n = nrow(p))
# aggregated ESS R10->R11 trstprl, weighted
e10 <- ess[wave == "R10" & !is.na(trstprl) & !is.na(w_any)]; e11 <- ess[wave == "R11" & !is.na(trstprl) & !is.na(w_any)]
out$ess_trstprl_delta_2022_24 <- weighted.mean(e11$trstprl, e11$w_any) - weighted.mean(e10$trstprl, e10$w_any)

# --- B3. Heterogeneity of FD, IPW, cluster by oblast (institutional trust index) ---
liws[, `:=`(dy = inst_trust_w2 - inst_trust_w1,
            edu3 = factor(edu3, levels = c("середня і нижче","середня спец.","вища")),
            domicil3 = factor(domicil3, levels = c("село","мале місто","велике місто")),
            macro = factor(macro, levels = c("Захід","Центр","Південь","Схід")))]
d <- liws[!is.na(dy) & !is.na(age10) & !is.na(female) & !is.na(edu3) & !is.na(domicil3) & !is.na(macro) & !is.na(moved_any) &
          !is.na(z_w1_cons_open) & !is.na(z_w1_st_se) & !is.na(z_inst_trust_w1) & !is.na(ipw) & !is.na(oblast)]
m <- feols(dy ~ age10 + female + edu3 + domicil3 + macro + moved_any + z_w1_cons_open + z_w1_st_se + z_inst_trust_w1,
           data = d, weights = ~ipw, cluster = ~oblast)
b <- coef(m); se <- se(m)
out$het_inst_trust <- list(n = nobs(m), beta_cons_open = unname(b["z_w1_cons_open"]), beta_st_se = unname(b["z_w1_st_se"]),
                           beta_trust_w1 = unname(b["z_inst_trust_w1"]), beta_east = unname(b["macroСхід"]),
                           se_east_cluster = unname(se["macroСхід"]), beta_age10 = unname(b["age10"]), beta_moved = unname(b["moved_any"]))

writeLines(jsonlite::toJSON(out, auto_unbox = TRUE, digits = 10, pretty = TRUE), "handoff/r_results.json")
cat("R done\n")
