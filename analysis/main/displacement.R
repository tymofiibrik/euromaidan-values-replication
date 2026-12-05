# Independent R check (fixest) of the main models of the displacement section against Python (statsmodels).
# Point estimates must agree to within 1e-6; SE in Python is HC3, in fixest it is HC1 ("hetero"), so we compare the coefficients.
suppressPackageStartupMessages({library(data.table); library(fixest)})
P <- 'data/'  # relative to article_A_values/analysis
df   <- fread(paste0(P, 'values_harmonized_2013_2022_2024.csv'), encoding = 'UTF-8', na.strings = c('', 'NA'))
liws <- fread(paste0(P, 'liws_panel_harmonized.csv'), encoding = 'UTF-8', na.strings = c('', 'NA'))

VALS <- c('v_conformity','v_tradition','v_security','v_benevolence','v_universalism','v_selfdirection','v_stimulation','v_hedonism','v_achievement','v_power')
HO   <- c('ho_conservation','ho_openness','ho_selftransc','ho_selfenh')
ATT  <- c('euftf','trstep','trstun','trstprl','trstplt','trstlgl','trstplc','ppltrst','pplfair','pplhlp','stfdem','stfgov','stfeco','stflife','happy','lrscale','rlgdgr','gincdif','freehms','imwbcnt','atchctr')

# ---- 1. Displaced vs non-displaced, R11
r11 <- df[wave == 'R11' & !is.na(displaced)]
r11[, age2 := age^2]
out <- rbindlist(lapply(c(VALS, HO, ATT), function(v) {
  sub <- na.omit(r11[, c(v, 'displaced','age','age2','female','edu3','domicil3','employed','macro_origin','macro'), with = FALSE])
  f1 <- as.formula(paste(v, '~ displaced + age + age2 + female + factor(edu3) + factor(domicil3) + employed'))
  f2 <- as.formula(paste(v, '~ displaced + age + age2 + female + factor(edu3) + factor(domicil3) + employed + factor(macro_origin)'))
  m1 <- feols(f1, sub, vcov = 'hetero'); m2 <- feols(f2, sub, vcov = 'hetero')
  data.table(var = v, n = nobs(m1), b_adj_R = coef(m1)['displaced'], se_adj_R = se(m1)['displaced'],
             b_adj_origin_R = coef(m2)['displaced'], se_adj_origin_R = se(m2)['displaced'])
}))
fwrite(out, 'handoff/r_displaced.csv')

# ---- 2. Weighted means by wave and Cohen's d (manual implementation)
wmean <- function(x, w) { ok <- !is.na(x) & !is.na(w); if (!any(ok)) return(NA_real_); sum(x[ok]*w[ok])/sum(w[ok]) }
wsd   <- function(x, w) { ok <- !is.na(x) & !is.na(w); if (sum(ok) < 2) return(NA_real_); mu <- wmean(x, w); sqrt(sum(w[ok]*(x[ok]-mu)^2)/sum(w[ok])) }
wd    <- function(x1, w1, x0, w0) (wmean(x1, w1) - wmean(x0, w0)) / sqrt((wsd(x1, w1)^2 + wsd(x0, w0)^2)/2)
r6 <- df[wave == 'R6']; r10 <- df[wave == 'R10']; r11a <- df[wave == 'R11']
terr <- rbindlist(lapply(c(VALS, HO, ATT), function(v) rbindlist(lapply(c('all','common23'), function(s) {
  f <- function(d) if (s == 'all') d else d[common23 == 1]
  a <- f(r6); b <- f(r10); cc <- f(r11a)
  data.table(var = v, sample = s, m2013_R = wmean(a[[v]], a$w_any), m2022_R = wmean(b[[v]], b$w_any), m2024_R = wmean(cc[[v]], cc$w_any),
             d_1322_R = wd(b[[v]], b$w_any, a[[v]], a$w_any), d_2224_R = wd(cc[[v]], cc$w_any, b[[v]], b$w_any), d_1324_R = wd(cc[[v]], cc$w_any, a[[v]], a$w_any))
}))))
fwrite(terr, 'handoff/r_territory.csv')

# ---- 3. LIWS panel: Δy ~ displacement + experience + controls, WLS with IPW
ATT_L <- c('atchctr','trstep','trstun','trstprl','trstlgl','trstplc','trstplt','trstprt','pplfair','pplhlp','stflife','stfeco','stfgov','stfdem','happy','rlgdgr','rlgatnd','pray','health')
L <- copy(liws)
L[, moved_internal := as.integer(chngplr %in% 3)]; L[, moved_abroad := as.integer(chngplr %in% 6)]; L[, moved_returned := as.integer(chngplr %in% c(2,4,5))]
L[, age2 := age^2]; L[, dwar := dwarlst]
lch <- rbindlist(lapply(ATT_L, function(v) {
  L[, dy := get(paste0(v, '_w2')) - get(paste0(v, '_w1'))]
  sub <- na.omit(L[, c('dy', paste0(v,'_w1'), 'moved_any','moved_internal','moved_abroad','moved_returned','expldh','expsfm','dwar','age','age2','female','edu3','domicil3','macro','ipw'), with = FALSE])
  mA <- feols(dy ~ moved_any + age + age2 + female + factor(edu3) + factor(domicil3) + factor(macro), sub, weights = ~ipw, vcov = 'hetero')
  mB <- feols(dy ~ moved_internal + moved_abroad + moved_returned + expldh + expsfm + dwar + age + age2 + female + factor(edu3) + factor(domicil3) + factor(macro), sub, weights = ~ipw, vcov = 'hetero')
  data.table(var = v, n = nobs(mB), b_moved_any_R = coef(mA)['moved_any'], b_moved_internal_R = coef(mB)['moved_internal'], b_moved_abroad_R = coef(mB)['moved_abroad'],
             b_moved_returned_R = coef(mB)['moved_returned'], b_expldh_R = coef(mB)['expldh'], b_expsfm_R = coef(mB)['expsfm'], b_dwar_R = coef(mB)['dwar'])
}))
fwrite(lch, 'handoff/r_liws.csv')
cat('R done:', nrow(out), nrow(terr), nrow(lch), '\n')
