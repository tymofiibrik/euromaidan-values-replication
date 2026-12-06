# Independent R replication of code/robustness_checks.py (official weights): Benjamini-Hochberg counts, joint Wald
# tests of the nine free value means (independent-respondent and design-based covariance), raw-score shifts, and the
# critical inflation of the 2013->2022 standard errors. Writes output/r_python_match_robustness.csv.
# Usage (from article_A_values/analysis, UTF-8 locale): Rscript code/robustness_checks.R
suppressPackageStartupMessages({library(data.table); library(jsonlite)})
py <- fromJSON("output/robustness_checks.json")
D <- fread("output/table_descriptive_dynamics.csv")
VALS <- c("v_conformity","v_tradition","v_security","v_benevolence","v_universalism","v_selfdirection","v_stimulation","v_hedonism","v_achievement","v_power","ho_conservation","ho_openness","ho_selftransc","ho_selfenh")
V10 <- VALS[1:10]; TRS <- c("2013_2022", "2022_2024", "2013_2024"); res <- list()
P <- rbindlist(lapply(TRS, function(t) data.table(var = D$var, transition = t, p = D[[paste0("p_", t)]])))
P[var %in% VALS, q := p.adjust(p, "BH")]
for (t in TRS) res[[paste0("values_sig_q_", t)]] <- c(P[var %in% VALS & transition == t, sum(q < .05)], py[[paste0("values_sig_q_", t)]])
h <- fread("data/values_harmonized_2013_2022_2024.csv", encoding = "UTF-8", na.strings = c("", "NA"))[common23 == TRUE]
h[, w_any := w_official]; J9 <- setdiff(V10, "v_stimulation")
mean_cov <- function(g, design) {
  g <- g[complete.cases(g[, c(J9, "w_any"), with = FALSE])]; w <- g$w_any; Y <- as.matrix(g[, ..J9]); mu <- colSums(w * Y) / sum(w); n <- nrow(g)
  Z <- w * sweep(Y, 2, mu) / sum(w)
  if (!design) return(list(mu = mu, V = crossprod(Z) * n / (n - 1)))
  t <- rowsum(Z, paste(g$stratum, g$psu)); hh <- sub(" .*", "", rownames(t)); grand <- colMeans(t); V <- matrix(0, 9, 9)
  for (s in unique(hh)) { A <- t[hh == s, , drop = FALSE]; nh <- nrow(A)
    A <- if (nh > 1) sweep(A, 2, colMeans(A)) else sweep(A, 2, grand); V <- V + (if (nh > 1) nh / (nh - 1) else 1) * crossprod(A) }
  list(mu = mu, V = V)
}
wald <- function(a, b, design = FALSE) { A <- mean_cov(h[wave == a], design); B <- mean_cov(h[wave == b], design); d <- B$mu - A$mu; as.numeric(t(d) %*% solve(A$V + B$V, d)) }
res$joint_2013_2022_indep <- c(wald("R6", "R10"), py$joint_2013_2022_indep$wald); res$joint_2022_2024_indep <- c(wald("R10", "R11"), py$joint_2022_2024_indep$wald)
res$joint_2022_2024_design <- c(wald("R10", "R11", TRUE), py$joint_2022_2024_design$wald); res$joint_2013_2024_indep <- c(wald("R6", "R11"), py$joint_2013_2024_indep$wald)
kish <- function(y, w) { m <- !is.na(y) & !is.na(w); y <- y[m]; w <- w[m]; n <- length(y); mu <- sum(w * y) / sum(w); sd <- sqrt(sum(w * (y - mu)^2) / sum(w) * n / (n - 1)); c(mu, sd, sd / sqrt(sum(w)^2 / sum(w^2))) }
rawd <- function(items, a, b) { x <- rowMeans(7 - as.matrix(h[, ..items]), na.rm = TRUE); x[h$n_val_items < 16] <- NA
  A <- kish(x[h$wave == a], h$w_any[h$wave == a]); B <- kish(x[h$wave == b], h$w_any[h$wave == b]); (B[1] - A[1]) / sqrt((A[2]^2 + B[2]^2) / 2) }
res$raw_d_power_2013_2022 <- c(rawd(c("imprich", "iprspot"), "R6", "R10"), py$raw_d_power_2013_2022)
res$raw_d_universalism_2013_2022 <- c(rawd(c("ipeqopt", "ipudrst", "impenv"), "R6", "R10"), py$raw_d_universalism_2013_2022)
A <- kish(h[wave == "R6"]$mrat[h[wave == "R6"]$n_val_items >= 16], h[wave == "R6"]$w_any[h[wave == "R6"]$n_val_items >= 16]); B <- kish(h[wave == "R10"]$mrat[h[wave == "R10"]$n_val_items >= 16], h[wave == "R10"]$w_any[h[wave == "R10"]$n_val_items >= 16])
res$mrat_d_2013_2022 <- c((B[1] - A[1]) / sqrt((A[2]^2 + B[2]^2) / 2), py$mrat_d_2013_2022)
z <- (D$m2022 - D$m2013) / sqrt(D$se2013^2 + D$se2022^2); crit <- abs(z) / qnorm(.975); names(crit) <- D$var
res$deff_min_critical_inflation <- c(min(crit[VALS][crit[VALS] > 1]), py$deff_min_critical_inflation)
res$deff_sig_at_1_5 <- c(sum(crit[VALS] > 1.5), py$deff_sig_at_1_5); res$deff_sig_at_2_0 <- c(sum(crit[VALS] > 2), py$deff_sig_at_2_0)
wcorr <- function(x, y, w) { m <- !is.na(x) & !is.na(y) & !is.na(w); x <- x[m]; y <- y[m]; w <- w[m]; mx <- sum(w * x) / sum(w); my <- sum(w * y) / sum(w)
  (sum(w * (x - mx) * (y - my)) / sum(w)) / sqrt(sum(w * (x - mx)^2) / sum(w) * sum(w * (y - my)^2) / sum(w)) }
g <- h[wave == "R10"]; res$corr_atch_axis_y_2022 <- c(wcorr(g$ho_selftransc - g$ho_selfenh, g$atchctr, g$w_any), py$corr_atch_axis_y_2022)
g <- h[wave == "R11"]; res$corr_atch_v_power_2024 <- c(wcorr(g$v_power, g$atchctr, g$w_any), py$corr_atch_v_power_2024)
out <- data.table(quantity = names(res), r = sapply(res, `[`, 1), python = sapply(res, `[`, 2)); out[, abs_diff := abs(r - python)]
fwrite(out, "output/r_python_match_robustness.csv"); print(out); cat("max |R - Python|:", max(out$abs_diff), "\n")
