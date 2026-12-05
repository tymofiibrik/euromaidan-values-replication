# -*- coding: utf-8 -*-
# Measurement invariance of the four higher-order dimensions across the three rounds; partial scalar invariance
# (intercepts freed by score tests), latent means and factor scores. The models are UNWEIGHTED (as in the first
# version); a weighted refit with the official weights is written as a check (handoff/invariance_weighted_fit.csv).
# Input: handoff/analytic.csv from code/build_inv_items.py. Run from article_A_values/analysis with the lavaan R.
# Sensitivity to invariance: MGCFA 4 dimensions × 3 waves; partial scalar invariance
# (lavTestScore for selecting released intercepts), latent means and factor scores for KOB.
suppressPackageStartupMessages({library(lavaan)})
d <- read.csv("handoff/analytic.csv", encoding = "UTF-8")
items <- c('ipcrtiv','imprich','ipeqopt','ipshabt','impsafe','impdiff','ipfrule','ipudrst','ipmodst','ipgdtim',
           'impfree','iphlppl','ipsuces','ipstrgv','ipadvnt','ipbhprp','iprspot','iplylfr','impenv','imptrad','impfun')
for (v in items) d[[v]] <- 7 - d[[v]]   # higher = more important
d$wave <- factor(d$wave, levels = c("R6","R10","R11"))
model <- '
 cons =~ ipfrule + ipbhprp + imptrad + ipmodst + impsafe + ipstrgv
 open =~ ipcrtiv + impfree + impdiff + ipadvnt + ipgdtim + impfun
 stra =~ iphlppl + iplylfr + ipeqopt + ipudrst + impenv
 senh =~ ipshabt + ipsuces + imprich + iprspot
'
fitfun <- function(...) cfa(model, d, group = "wave", estimator = "MLR", missing = "fiml", ...)
fit_m <- fitfun(group.equal = "loadings")
fit_s <- fitfun(group.equal = c("loadings","intercepts"))
cfi <- function(f) fitMeasures(f, c("cfi.robust","rmsea.robust","srmr"))
freed <- c(); fit_p <- fit_s
for (k in 1:6) {
  if (cfi(fit_p)[1] - cfi(fit_m)[1] > -0.01) break
  pt <- parTable(fit_p)
  st <- lavTestScore(fit_p, epc = FALSE)$uni
  st$var <- pt$lhs[match(st$lhs, pt$plabel)]; st$op <- pt$op[match(st$lhs, pt$plabel)]
  st <- st[st$op == "~1" & !(st$var %in% freed), ]
  agg <- aggregate(X2 ~ var, st, sum); cand <- agg$var[which.max(agg$X2)]
  freed <- c(freed, cand)
  fit_p <- fitfun(group.equal = c("loadings","intercepts"), group.partial = paste0(freed, "~1"))
}
fits <- rbind(metric = cfi(fit_m), scalar = cfi(fit_s), partial_scalar = cfi(fit_p))
write.csv(data.frame(model = rownames(fits), fits, freed = paste(freed, collapse = ";")), "handoff/invariance_partial_fit.csv", row.names = FALSE)
pe <- parameterEstimates(fit_p)
lm_ <- pe[pe$op == "~1" & pe$lhs %in% c("cons","open","stra","senh"), c("lhs","group","est","se","ci.lower","ci.upper")]
lm_$wave <- levels(d$wave)[lm_$group]
write.csv(lm_, "handoff/latent_means_partial.csv", row.names = FALSE)
fs <- do.call(rbind, lapply(1:3, function(g) { x <- lavPredict(fit_p, type = "lv", method = "regression")[[g]]
  data.frame(rid = d$rid[as.integer(d$wave) == g], x) }))
colnames(fs) <- c("rid","fs_cons","fs_open","fs_stra","fs_senh")
write.csv(fs, "handoff/factor_scores_partial.csv", row.names = FALSE)
print(fits); cat("freed:", freed, "\n")

# check: the same three models with sampling weights (official scheme); robust fit measures
wfit <- tryCatch({
  fw <- function(...) cfa(model, d, group = "wave", estimator = "MLR", missing = "fiml", sampling.weights = "w_official", ...)
  fm <- fw(group.equal = "loadings"); fsc <- fw(group.equal = c("loadings","intercepts"))
  fp <- fw(group.equal = c("loadings","intercepts"), group.partial = paste0(freed, "~1"))
  pe2 <- parameterEstimates(fp); l2 <- pe2[pe2$op == "~1" & pe2$lhs %in% c("cons","open","stra","senh"), c("lhs","group","est","se")]
  l2$wave <- levels(d$wave)[l2$group]; write.csv(l2, "handoff/latent_means_partial_weighted.csv", row.names = FALSE)
  rbind(metric = cfi(fm), scalar = cfi(fsc), partial_scalar = cfi(fp))
}, error = function(e) { cat("weighted refit failed:", conditionMessage(e), "\n"); NULL })
if (!is.null(wfit)) write.csv(data.frame(model = rownames(wfit), wfit, freed = paste(freed, collapse = ";")), "handoff/invariance_weighted_fit.csv", row.names = FALSE)
print(wfit)
