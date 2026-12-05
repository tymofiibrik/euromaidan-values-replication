# Independent R computation of the correspondence-analysis value map (Figure 1; Python: code/value_map_ca.py).
# Input : output/value_map_ca_means.csv (weighted means of the ten value scores in every country-round; shipped, so no raw data are needed)
# Output: output/r_python_match_value_map_ca.csv (R and Python coordinates of all country-rounds and of the ten values; absolute differences)
# The correspondence analysis is written out with base R (svd), not taken from a package, so that every step is visible.
# Usage (from article_A_values/analysis): Rscript code/value_map_ca.R
M  <- read.csv("output/value_map_ca_means.csv", check.names = FALSE)
V  <- setdiff(names(M), c("cntry", "round"))
N  <- as.matrix(M[, V])
P  <- N / sum(N); r <- rowSums(P); cc <- colSums(P)
S  <- (P - r %o% cc) / sqrt(r %o% cc)
sv <- svd(S)
Gam <- (sv$v / sqrt(cc))[, 1:2]                      # standard coordinates of the values
Gp  <- (sv$v %*% diag(sv$d) / sqrt(cc))[, 1:2]       # principal coordinates of the values
sg  <- c(sign(Gp[V == "v_hedonism", 1]), sign(Gp[V == "v_power", 2]))   # hedonism on the right, power at the top
Gam <- sweep(Gam, 2, sg, `*`); Gp <- sweep(Gp, 2, sg, `*`)
Fr  <- (N / rowSums(N)) %*% Gam                      # principal coordinates of the country-rounds
py  <- read.csv("output/value_map_ca_all_rounds.csv"); pv <- read.csv("output/value_map_ca_value_positions.csv", row.names = 1)
stopifnot(all(py$cntry == M$cntry), all(py$round == M$round), all(rownames(pv) == V))
out <- rbind(
  data.frame(kind = "country-round", key = paste(M$cntry, M$round), x_r = Fr[, 1], y_r = Fr[, 2], x_py = py$ca_x, y_py = py$ca_y),
  data.frame(kind = "value", key = V, x_r = Gp[, 1], y_r = Gp[, 2], x_py = pv$x, y_py = pv$y))
out$abs_dx <- abs(out$x_r - out$x_py); out$abs_dy <- abs(out$y_r - out$y_py)
write.csv(out, "output/r_python_match_value_map_ca.csv", row.names = FALSE)
cat("rows:", nrow(out), " max |R - Python|:", max(out$abs_dx, out$abs_dy), " inertia shares:", round((sv$d^2 / sum(sv$d^2))[1:2], 4), "\n")
stopifnot(max(out$abs_dx, out$abs_dy) < 1e-8)
