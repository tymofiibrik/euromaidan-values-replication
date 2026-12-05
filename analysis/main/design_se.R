# Design-based standard errors by Taylor linearisation, written out by hand (the `survey` package is not
# available in the build environment). Independent R replication of code/design_se.py + code/descriptives.py.
# Weighted mean as a ratio estimator; linearised value z_i = w_i (y_i - ybar) / sum(w) inside the domain, 0 outside;
# Var = sum_h n_h/(n_h-1) sum_j (z_hj - zbar_h)^2 over PSU totals z_hj; single-PSU strata are centred at the grand
# mean of PSU totals ('adjust'); no finite-population correction.
# Usage (from article_A_values/analysis): Rscript code/design_se.R [scheme=official]
suppressPackageStartupMessages(library(data.table))
args <- commandArgs(trailingOnly = TRUE); scheme <- if (length(args) >= 1) args[1] else "official"
out <- if (scheme == "official") "output" else paste0("output_", scheme)
hand <- if (scheme == "official") "handoff" else paste0("handoff_", scheme)
dir.create(hand, showWarnings = FALSE)
h <- fread("data/values_harmonized_2013_2022_2024.csv", encoding = "UTF-8", na.strings = c("", "NA"))
h[, w_any := get(paste0("w_", scheme))]
design_mean <- function(y, w, stratum, psu, domain) {
  dom <- !is.na(y) & !is.na(w) & domain
  wv <- ifelse(is.na(w), 0, w); yv <- ifelse(is.na(y), 0, y)
  W <- sum(wv[dom]); mu <- sum(wv[dom] * yv[dom]) / W
  z <- ifelse(dom, wv * (yv - mu) / W, 0)
  t <- data.table(h = stratum, j = psu, z = z)[, .(z = sum(z)), by = .(h, j)]
  grand <- mean(t$z)
  v <- t[, .(v = if (.N > 1) .N / (.N - 1) * sum((z - mean(z))^2) else (z[1] - grand)^2), by = h]
  c(mean = mu, se = sqrt(sum(v$v)), n = sum(dom))
}
kish <- function(y, w) {
  m <- !is.na(y) & !is.na(w); y <- y[m]; w <- w[m]; n <- length(y)
  mu <- sum(w * y) / sum(w); sd <- sqrt(sum(w * (y - mu)^2) / sum(w) * n / (n - 1))
  c(mean = mu, sd = sd, se = sd / sqrt(sum(w)^2 / sum(w^2)))
}
VARS <- c("v_conformity","v_tradition","v_security","v_benevolence","v_universalism","v_selfdirection","v_stimulation",
          "v_hedonism","v_achievement","v_power","ho_conservation","ho_openness","ho_selftransc","ho_selfenh",
          "euftf","trstep","trstun","trstprl","trstplt","trstlgl","trstplc","ppltrst","pplfair","pplhlp","stfdem",
          "stfgov","stfeco","stflife","happy","lrscale","rlgdgr","gincdif","freehms","imwbcnt")
f10 <- h[wave == "R10"]; f11 <- h[wave == "R11"]
res <- rbindlist(lapply(VARS, function(v) {
  d10 <- design_mean(f10[[v]], f10$w_any, f10$stratum, f10$psu, f10$common23 == TRUE)
  d11 <- design_mean(f11[[v]], f11$w_any, f11$stratum, f11$psu, f11$common23 == TRUE)
  k10 <- kish(f10[common23 == TRUE][[v]], f10[common23 == TRUE]$w_any); k11 <- kish(f11[common23 == TRUE][[v]], f11[common23 == TRUE]$w_any)
  sdp <- sqrt((k10[["sd"]]^2 + k11[["sd"]]^2) / 2)
  data.table(var = v, diff_raw = d11[["mean"]] - d10[["mean"]], sd_pooled = sdp, d = (d11[["mean"]] - d10[["mean"]]) / sdp,
             se_kish = sqrt(k10[["se"]]^2 + k11[["se"]]^2), se_design = sqrt(d10[["se"]]^2 + d11[["se"]]^2))
}))
fwrite(res, file.path(hand, "design_se_R.csv"))
py <- fread(file.path(out, "design_se_shifts.csv"))
m <- merge(res, py, by = "var", suffixes = c("_R", "_py"))
cmp <- data.table(quantity = c("diff_raw", "d", "se_kish", "se_design"),
                  max_abs_diff = c(max(abs(m$diff_raw_R - m$diff_raw_py)), max(abs(m$d_R - m$d_py)),
                                   max(abs(m$se_kish_R - m$se_kish_py)), max(abs(m$se_design_R - m$se_design_py))), n_compared = nrow(m))
fwrite(cmp, file.path(out, "r_python_match_design_se.csv")); print(cmp)
