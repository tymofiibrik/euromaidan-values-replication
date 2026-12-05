# Independent R replication of the Shapley point estimates of code/sources_shapley.py.
# Input: handoff/sources_frame.csv (written by sources_of_change.py). Output: output/r_python_match_shapley.csv.
# Usage (from article_A_values/analysis, UTF-8 locale): Rscript code/sources_shapley.R
suppressPackageStartupMessages(library(data.table))
CH <- c("agegrp","female","edu3","domicil3","macro","class5","paidwork","selfemp","superv","hh3","lang2","den6","relig3","party3")
E <- fread("handoff/sources_frame.csv", encoding = "UTF-8", na.strings = "", colClasses = list(character = CH))
BL <- list(A = c("agegrp","female","edu3","domicil3","macro"), B = c("class5","paidwork","selfemp","superv","hh3"), C = c("lang2","den6","relig3"), D = "party3")
OUTS <- c("y","x","v_power","v_universalism","v_hedonism","v_security","v_selfdirection","v_achievement")
E <- E[common23 %in% c(TRUE, "True", "TRUE") & cov_ok %in% c(TRUE, "True", "TRUE")]
wm <- function(v, w) { m <- !is.na(v) & !is.na(w); sum(v[m] * w[m]) / sum(w[m]) }
dflw <- function(a, b, cols) {
  d <- rbind(cbind(a, .b = 0), cbind(b, .b = 1)); fw <- ifelse(d$.b == 1, d$w / sum(d$w[d$.b == 1]), d$w / sum(d$w[d$.b == 0])) * nrow(d) / 2
  rhs <- paste(cols, collapse = " + "); if (all(c("agegrp","female") %in% cols)) rhs <- paste(rhs, "+ agegrp:female")
  g <- suppressWarnings(glm(as.formula(paste(".b ~", rhs)), data = d, weights = fw, family = quasibinomial()))
  p <- pmin(pmax(fitted(g)[d$.b == 0], 1e-4), 1 - 1e-4); a$w * p / (1 - p)
}
K <- names(BL); subs <- unlist(lapply(1:4, function(r) combn(K, r, simplify = FALSE)), recursive = FALSE)
res <- rbindlist(lapply(list(c("R6","R10","2013→2022"), c("R10","R11","2022→2024")), function(tr) {
  a <- E[wave == tr[1]]; b <- E[wave == tr[2]]
  M <- list(); M[["0"]] <- sapply(OUTS, function(o) wm(a[[o]], a$w))
  for (s in subs) { w <- dflw(a, b, unlist(BL[s])); M[[paste(s, collapse = "")]] <- sapply(OUTS, function(o) wm(a[[o]], w)) }
  rbindlist(lapply(OUTS, function(o) { v <- function(s) M[[if (length(s)) paste(sort(s), collapse = "") else "0"]][[o]] - M[["0"]][[o]]
    sh <- sapply(K, function(k) { rest <- setdiff(K, k); tot <- 0
      for (r in 0:3) for (s in (if (r == 0) list(character(0)) else combn(rest, r, simplify = FALSE))) tot <- tot + factorial(r) * factorial(3 - r) / factorial(4) * (v(c(s, k)) - v(s)); tot })
    data.table(transition = tr[3], outcome = o, component = paste0("shapley_", K), est_R = sh) }))
}))
py <- fread("output/sources_shapley.csv", encoding = "UTF-8")[, .(transition, outcome, component, est)]
m <- merge(res, py, by = c("transition","outcome","component")); m[, abs_diff := abs(est_R - est)]
fwrite(m[, .(n_compared = .N, max_abs_diff = max(abs_diff)), by = component], "output/r_python_match_shapley.csv"); print(m[, .(n_compared = .N, max_abs_diff = max(abs_diff)), by = component])
