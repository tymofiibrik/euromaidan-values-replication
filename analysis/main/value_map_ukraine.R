# Independent R replication of the Ukrainian coordinates on the two Schwartz axes (code/value_map_coordinates.py).
# 2005-2011: data/ua_pvq_items_r2_r5.csv (Ukrainian respondents of the integrated ESS rounds 2-5, pspwght);
# 2013, 2022, 2024: data/values_harmonized_2013_2022_2024.csv on the 23 common oblasts, weight scheme w_official.
# Usage (from article_A_values/analysis): Rscript code/value_map_ukraine.R
suppressPackageStartupMessages(library(data.table))
ITEMS <- c('ipcrtiv','imprich','ipeqopt','ipshabt','impsafe','impdiff','ipfrule','ipudrst','ipmodst','ipgdtim','impfree',
           'iphlppl','ipsuces','ipstrgv','ipadvnt','ipbhprp','iprspot','iplylfr','impenv','imptrad','impfun')
VAL <- list(security = c('impsafe','ipstrgv'), conformity = c('ipfrule','ipbhprp'), tradition = c('ipmodst','imptrad'),
            benevolence = c('iphlppl','iplylfr'), universalism = c('ipeqopt','ipudrst','impenv'), selfdirection = c('ipcrtiv','impfree'),
            stimulation = c('impdiff','ipadvnt'), hedonism = c('ipgdtim','impfun'), achievement = c('ipshabt','ipsuces'), power = c('imprich','iprspot'))
axes <- function(d) {
  R <- as.matrix(d[, ..ITEMS]); R[!(R %in% 1:6)] <- NA; R <- 7 - R
  nv <- rowSums(!is.na(R)); mr <- rowMeans(R, na.rm = TRUE)
  v <- sapply(VAL, function(cc) rowMeans(R[, cc, drop = FALSE], na.rm = TRUE) - mr)
  cons <- rowMeans(v[, c('security','conformity','tradition')], na.rm = TRUE); open <- rowMeans(v[, c('selfdirection','stimulation','hedonism')], na.rm = TRUE)
  stra <- rowMeans(v[, c('benevolence','universalism')], na.rm = TRUE); senh <- rowMeans(v[, c('achievement','power')], na.rm = TRUE)
  x <- open - cons; y <- stra - senh; x[nv < 16] <- NA; y[nv < 16] <- NA
  list(x = x, y = y)
}
wm <- function(y, w) { m <- !is.na(y) & !is.na(w) & w > 0; c(sum(w[m] * y[m]) / sum(w[m]), sum(m)) }
u <- fread("data/ua_pvq_items_r2_r5.csv"); a <- axes(u); u[, `:=`(x = a$x, y = a$y)]
r1 <- u[, .(x = wm(x, pspwght)[1], y = wm(y, pspwght)[1], n = wm(x, pspwght)[2]), by = .(round = essround)]
h <- fread("data/values_harmonized_2013_2022_2024.csv", encoding = "UTF-8", na.strings = c("", "NA"))[common23 == TRUE]
a <- axes(h); h[, `:=`(x = a$x, y = a$y)]
r2 <- h[, .(x = wm(x, w_official)[1], y = wm(y, w_official)[1], n = wm(x, w_official)[2]), by = wave]
r2[, round := c(R6 = 6, R10 = 10, R11 = 11)[wave]][, wave := NULL]
res <- rbind(r1, r2)[order(round)]; dir.create("handoff", showWarnings = FALSE); fwrite(res, "handoff/value_map_ukraine_R.csv")
py <- fread("output/value_map_plotted.csv")[cntry == "UA", .(round, x_py = x, y_py = y, n_py = n)]
m <- merge(res, py, by = "round"); m[, `:=`(abs_dx = abs(x - x_py), abs_dy = abs(y - y_py))]
fwrite(m, "output/r_python_match_value_map.csv"); print(m)
cat("max |R - Python|:", max(m$abs_dx, m$abs_dy), "\n")
