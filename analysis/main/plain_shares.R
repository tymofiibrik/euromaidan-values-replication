# Independent R replication of code/plain_shares.py (official weights, common territory):
# (a) share answering 'like me' or 'very much like me' (answers 1-2 of 6) to twelve portraits, by round;
# (b) share of each round below the 2013 weighted median of nine scores;
# (c) share ranking self-transcendence above self-enhancement, and openness above conservation.
# Writes output/r_python_match_plain_shares.csv.
# Usage (from article_A_values/analysis, UTF-8 locale): Rscript code/plain_shares.R
suppressPackageStartupMessages(library(data.table))
h <- fread("data/values_harmonized_2013_2022_2024.csv", encoding = "UTF-8", na.strings = c("", "NA"))[common23 == TRUE]
h[, w := w_official]
py <- fread("output/plain_shares.csv", encoding = "UTF-8")
ITEMS <- c("imprich","iprspot","ipsuces","ipshabt","ipeqopt","ipudrst","impenv","impfree","ipcrtiv","impsafe","ipstrgv","ipfrule")
SCORES <- c("v_power","v_achievement","v_universalism","v_selfdirection","v_security","ho_selfenh","ho_selftransc","ho_openness","ho_conservation")
wshare <- function(flag, w) { m <- !is.na(flag) & !is.na(w); c(sum(w[m] * flag[m]) / sum(w[m]), sum(m)) }
wmedian <- function(x, w) { m <- !is.na(x) & !is.na(w); x <- x[m]; w <- w[m]; o <- order(x); cw <- cumsum(w[o]) / sum(w); x[o][which(cw >= 0.5)[1]] }
rows <- list(); WV <- c(R6 = 2013, R10 = 2022, R11 = 2024); g6 <- h[wave == "R6"]
for (wv in names(WV)) {
  g <- h[wave == wv]
  for (it in ITEMS) { v <- g[[it]]; v[!(v %in% 1:6)] <- NA; s <- wshare(as.numeric(v <= 2), g$w)
    rows[[length(rows) + 1]] <- data.table(kind = "like me (answers 1-2)", var = it, year = WV[[wv]], share_R = s[1], n_R = s[2]) }
  for (sc in SCORES) { med <- wmedian(g6[[sc]], g6$w); s <- wshare(as.numeric(g[[sc]] < med), g$w)
    rows[[length(rows) + 1]] <- data.table(kind = "below the 2013 median", var = sc, year = WV[[wv]], share_R = s[1], n_R = s[2]) }
  y <- g$ho_selftransc - g$ho_selfenh; x <- g$ho_openness - g$ho_conservation
  s <- wshare(as.numeric(y > 0), g$w); rows[[length(rows) + 1]] <- data.table(kind = "ranking", var = "self-transcendence above self-enhancement", year = WV[[wv]], share_R = s[1], n_R = s[2])
  s <- wshare(as.numeric(x > 0), g$w); rows[[length(rows) + 1]] <- data.table(kind = "ranking", var = "openness above conservation", year = WV[[wv]], share_R = s[1], n_R = s[2])
}
R <- rbindlist(rows); M <- merge(py, R, by = c("kind", "var", "year"))
stopifnot(nrow(M) == nrow(py), nrow(M) == nrow(R))
M[, abs_diff := abs(share - share_R)]; stopifnot(all(M$n == M$n_R))
fwrite(M[, .(kind, var, year, python = share, R = share_R, abs_diff)], "output/r_python_match_plain_shares.csv")
cat("plain shares:", nrow(M), "quantities, max |diff| =", max(M$abs_diff), "\n")
