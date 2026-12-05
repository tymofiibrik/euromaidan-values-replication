# Independent R replication of the POINT estimates of code/sources_of_change.py (no bootstrap):
# territory, change on the common territory, the four sequential composition blocks (logit reweighting of the earlier
# wave to the later one), displacement, within-cohort change and replacement.
# Input: handoff/sources_frame.csv (analysis frame written by the Python script). Output: output/r_python_match_sources.csv.
# Usage (from article_A_values/analysis, UTF-8 locale): Rscript code/sources_of_change.R
suppressPackageStartupMessages(library(data.table))
E <- fread("handoff/sources_frame.csv", encoding = "UTF-8", na.strings = "", colClasses = list(character = c("agegrp","female","edu3","domicil3","macro","class5","paidwork","selfemp","superv","hh3","lang2","den6","relig3","party3")))
BL <- list(A = c("agegrp","female","edu3","domicil3","macro"), B = c("class5","paidwork","selfemp","superv","hh3"), C = c("lang2","den6","relig3"), D = "party3")
OUTS <- c("y","x","v_power","v_universalism","v_hedonism","v_security","v_selfdirection","v_achievement")
E[, common := common23 %in% c(TRUE, "True", "TRUE")]; E[, ok := cov_ok %in% c(TRUE, "True", "TRUE")]
wm <- function(v, w) { m <- !is.na(v) & !is.na(w); sum(v[m] * w[m]) / sum(w[m]) }
dflw <- function(a, b, cols) {
  d <- rbind(cbind(a, .b = 0), cbind(b, .b = 1))
  fw <- ifelse(d$.b == 1, d$w / sum(d$w[d$.b == 1]), d$w / sum(d$w[d$.b == 0])) * nrow(d) / 2
  rhs <- paste(cols, collapse = " + "); if (all(c("agegrp","female") %in% cols)) rhs <- paste(rhs, "+ agegrp:female")
  g <- suppressWarnings(glm(as.formula(paste(".b ~", rhs)), data = d, weights = fw, family = quasibinomial()))
  p <- pmin(pmax(fitted(g)[d$.b == 0], 1e-4), 1 - 1e-4); a$w * p / (1 - p)
}
res <- rbindlist(lapply(list(c("R6","R10","2013→2022"), c("R10","R11","2022→2024")), function(tr) {
  a_all <- E[wave == tr[1]]; a <- a_all[common == TRUE]; b <- E[wave == tr[2] & common == TRUE]; ac <- a[ok == TRUE]; bc <- b[ok == TRUE]
  W <- list(base = ac$w); cum <- c(); for (k in names(BL)) { cum <- c(cum, BL[[k]]); W[[k]] <- dflw(ac, bc, cum) }
  rbindlist(lapply(OUTS, function(o) {
    mm <- sapply(W, function(w) wm(ac[[o]], w)); blocks <- diff(mm)
    aa <- a[by >= 1930 & by <= 1994]; bb <- b[by >= 1930 & by <= 1994]; aa[, cb := by %/% 5 * 5]; bb[, cb := by %/% 5 * 5]
    pa <- aa[, .(pa = sum(w)), by = cb]; pa[, pa := pa / sum(pa)]; pb <- bb[, .(pb = sum(w)), by = cb]; pb[, pb := pb / sum(pb)]
    bb <- merge(bb, merge(pa, pb, by = "cb", all = TRUE), by = "cb", all.x = TRUE); bb[, bw := w * ifelse(is.na(pa / pb), 0, pa / pb)]
    wc <- wm(bb[[o]], bb$bw) - wm(aa[[o]], aa$w)
    disp <- if (tr[2] == "R11") wm(b[[o]], b$w) - wm(b[is.na(displaced) | displaced != 1][[o]], b[is.na(displaced) | displaced != 1]$w) else 0
    data.table(transition = tr[3], outcome = o, component = c("territory","change_common","block_A","block_B","block_C","block_D","displacement","within_cohort","replacement"),
               est_R = c(wm(a[[o]], a$w) - wm(a_all[[o]], a_all$w), wm(b[[o]], b$w) - wm(a[[o]], a$w), blocks[["A"]], blocks[["B"]], blocks[["C"]], blocks[["D"]], disp, wc,
                         wm(b[[o]], b$w) - wm(a[[o]], a$w) - wc))
  }))
}))
py <- fread("output/sources_of_change.csv", encoding = "UTF-8")[, .(transition, outcome, component, est)]
m <- merge(res, py, by = c("transition","outcome","component")); m[, abs_diff := abs(est_R - est)]
fwrite(m, "handoff/sources_R.csv")
cmp <- m[, .(n_compared = .N, max_abs_diff = max(abs_diff)), by = component]; fwrite(cmp, "output/r_python_match_sources.csv"); print(cmp)
