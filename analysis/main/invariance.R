# Measurement invariance of the four higher-order dimensions across the three ESS rounds (MGCFA, MLR, FIML, unweighted):
# configural, metric and scalar models. Writes handoff/invariance_fit_all.csv with naive, scaled and robust fit measures.
# Input: inv_items.csv from code/build_inv_items.py (common territory). Sampling weights do not enter these models.
# Usage (from article_A_values/analysis, with the R that has lavaan): Rscript code/invariance.R
suppressMessages(library(lavaan))
d <- read.csv("inv_items.csv"); d$wave <- factor(d$wave, levels = c("R6", "R10", "R11"))
model <- '
 conservation =~ ipfrule + ipbhprp + ipmodst + imptrad + impsafe + ipstrgv
 openness     =~ ipcrtiv + impfree + impdiff + ipadvnt + ipgdtim + impfun
 selftransc   =~ iphlppl + iplylfr + ipeqopt + ipudrst + impenv
 selfenh      =~ ipshabt + ipsuces + imprich + iprspot
'
fits <- list(configural = cfa(model, data = d, group = "wave", estimator = "MLR", missing = "ML"),
             metric     = cfa(model, data = d, group = "wave", estimator = "MLR", missing = "ML", group.equal = "loadings"),
             scalar     = cfa(model, data = d, group = "wave", estimator = "MLR", missing = "ML", group.equal = c("loadings", "intercepts")))
fm <- c("chisq", "chisq.scaled", "df", "cfi", "cfi.scaled", "cfi.robust", "rmsea", "rmsea.scaled", "rmsea.robust", "srmr")
out <- do.call(rbind, lapply(names(fits), function(n) { v <- round(as.numeric(fitMeasures(fits[[n]], fm)), 4); names(v) <- fm; data.frame(model = n, t(v), check.names = FALSE) }))
dir.create("handoff", showWarnings = FALSE); write.csv(out, "handoff/invariance_fit_all.csv", row.names = FALSE); print(out)
