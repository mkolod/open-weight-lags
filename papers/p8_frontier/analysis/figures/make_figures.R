# Paper 8 figures (v14), docs/figure_style.md. POST-FREEZE PRESENTATION: draws the tidy CSVs that
# make_inputs.py wrote from papers/p8_frontier/analysis/lag_record.json. No estimation here.
# Usage (repo root of a checkout with the renv library):
#   Rscript <this file> <data_dir> <out_dir> [popsci_out_dir]
# Margins (preregistration section 2): H1a 6 +/- 3 months. Estimates carry the stored 90% and 95% intervals.
source("R/figures/theme_ailabor.R")
suppressPackageStartupMessages(library(patchwork))

args <- commandArgs(trailingOnly = TRUE)
data_dir <- args[1]
out <- args[2]
blue <- AIL_OKABE_ITO[["blue"]]
verm <- AIL_OKABE_ITO[["vermillion"]]
green <- AIL_OKABE_ITO[["green"]]
purple <- AIL_OKABE_ITO[["purple"]]
rd <- function(f) utils::read.csv(file.path(data_dir, f), check.names = FALSE, encoding = "UTF-8")
num <- function(x, d = 2) sub("^-", "−", formatC(x, format = "f", digits = d))
cap <- function(...) paste(c(...), collapse = "\n")
ink_mix <- function(mode, w) ail_mix(ail_mode(mode)$ink, ail_mode(mode)$paper, w)
txt <- function(mode, ...) annotate("text", ..., size = 8, size.unit = "pt", family = ail_font(),
                                    colour = ink_mix(mode, 0.65))
POST <- "Post-freeze presentation of the frozen run (2026-11-06 UTC)."
POST_C <- "Post-freeze presentation of the frozen run (2026-11-06 UTC); Epoch's rule uses the corrected draws of 22 December."
POST_R <- "Post-freeze presentation of the frozen run (2026-11-06 UTC); Epoch's rule uses the corrected draws of 22 December."
LV2 <- c(0.9, 0.95)
CUTOFF <- as.Date("2026-10-01")

# ---- 1. Frontier records and the months until open weights matched them -----------------------
rec <- rd("records.csv")
rec$record <- as.Date(rec$record)
rec$caught <- as.Date(rec$caught)
rec$done <- rec$event == 1
fig_records <- function(mode) {
  step <- rbind(rec[, c("record", "level")], data.frame(record = CUTOFF, level = max(rec$level)))
  ggplot() +
    geom_step(data = step, aes(x = record, y = level), colour = ail_col(blue, mode), linewidth = ail_lw(0.9)) +
    geom_segment(data = rec, aes(x = record, xend = caught, y = level, yend = level),
                 colour = ail_col(verm, mode), linewidth = ail_lw(0.7)) +
    geom_point(data = rec[rec$done, ], aes(x = caught, y = level), colour = ail_col(verm, mode), size = 1.3) +
    geom_point(data = rec[!rec$done, ], aes(x = caught, y = level), colour = ail_col(verm, mode), size = 4,
               shape = 62) +
    geom_point(data = rec, aes(x = record, y = level), shape = 21, fill = ail_mode(mode)$paper,
               colour = ail_col(blue, mode), size = 1.5, stroke = 0.8) +
    txt(mode, x = as.Date("2023-04-15"), y = 160, hjust = 0,
        label = "Blue: frontier record (best publicly usable model)\nOrange: months until an open-weight model matched it\n> still unmatched at the October 2026 cut-off") +
    scale_x_date(breaks = seq(as.Date("2023-06-01"), as.Date("2026-06-01"), by = "6 months"), date_labels = "%b %Y",
                 limits = as.Date(c("2023-02-01", "2026-11-15"))) +
    labs(title = "Time until an open-weight model matched each public ECI record",
         subtitle = "Epoch Capabilities Index, point scores. Median wait 7 months (19 records, 4 still unmatched)",
         x = NULL, y = "ECI") +
    theme_ailabor(mode) +
    labs(caption = cap("Epoch AI Benchmarking Hub (CC BY 4.0), vintage of record; publicly usable = API, open weights or hosted access.",
                       "A lab could lose first place to a rival long before that match. Score error is not drawn here.", POST))
}
ail_save(fig_records, "p8_records", out, height = 4.2)

# ---- 2. The lag over time -----------------------------------------------------------------------
lag <- rd("lags.csv")
lag$month <- as.Date(lag$month)
mn <- rd("lag_means.csv")
cols <- c("L_O" = blue, "L_F" = verm, "L_O^E" = green)
labs_ <- c("L_O" = "Open weights (primary)", "L_F" = "Other-lab followers", "L_O^E" = "Open weights,\nEpoch's rule\n(approximation)")
fig_lags <- function(mode) {
  m <- ail_mode(mode)
  ends <- do.call(rbind, lapply(names(cols), function(s) {
    z <- lag[lag$series == s, ]
    data.frame(x = max(z$month) + 12, y = z$lag[nrow(z)] + c("L_O" = 0, "L_F" = -0.2, "L_O^E" = 0.2)[[s]],
               label = labs_[[s]], colour = ail_col(cols[[s]], mode))
  }))
  ggplot() +
    annotate("rect", xmin = -Inf, xmax = Inf, ymin = 3, ymax = 9, fill = ail_mix(m$ink, m$paper, 0.09)) +
    geom_hline(yintercept = 6, colour = ink_mix(mode, 0.5), linewidth = 0.3) +
    lapply(names(cols), function(s) geom_step(data = lag[lag$series == s, ], aes(x = month, y = lag),
                                              colour = ail_col(cols[[s]], mode), linewidth = ail_lw(if (s == "L_O") 1.0 else 0.6))) +
    geom_hline(yintercept = mn$mean[mn$series == "L_O"], colour = ail_col(blue, mode), linewidth = 0.3, linetype = "22") +
    txt(mode, x = as.Date("2024-08-15"), y = 9.5, hjust = 0, label = "Gray: 6 ± 3 months, the reference range fixed before the analysis") +
    txt(mode, x = as.Date("2024-08-15"), y = 12.5, hjust = 0,
        label = sprintf("Dotted: window mean, %s months; middle 90%%\nof Epoch's 500 bootstrap refits %s–%s", num(mn$mean[1]), num(mn$score_lo[1]), num(mn$score_hi[1]))) +
    ail_end_labels(ends, size_pt = 8) +
    scale_x_date(date_breaks = "6 months", date_labels = "%b %Y", expand = expansion(mult = c(0.01, 0.02))) +
    scale_y_continuous(breaks = seq(0, 15, 3)) +
    labs(title = "How many months ago the frontier was where open weights are now",
         subtitle = "Monthly lag L(t) = t − first month the frontier reached today's best open-weight ECI; window 2024-01 to 2026-10 (T = 34)",
         x = NULL, y = "months") +
    theme_ailabor(mode) + theme(plot.margin = margin(6, 78, 6, 6)) +
    labs(caption = cap("Point scores. Epoch's rule, monthly approximation: matched once the frontier model is not significantly better (5% of paired draws).",
                       "Other-lab followers: best publicly usable model, open or closed, of any lab other than the leader.", POST_C))
}
ail_save(fig_lags, "p8_lags", out, height = 4.2)

# ---- 3. The lag under every robustness definition -------------------------------------------------
rb <- rd("lag_robustness.csv")
rb$x <- factor(rb$label, levels = rev(rb$label[order(rb$order)]))
fig_rob <- function(mode) {
  m <- ail_mode(mode)
  ggplot() +
    annotate("rect", ymin = -Inf, ymax = Inf, xmin = 3, xmax = 9, fill = ail_mix(m$ink, m$paper, 0.09)) +
    geom_vline(xintercept = 6, colour = ink_mix(mode, 0.5), linewidth = 0.3) +
    ail_pointintervals(rb[rb$group == "robust", ], blue, mode, x = "x", levels = LV2, horizontal = TRUE, point_size = 1.5) +
    ail_pointintervals(rb[rb$group == "primary", ], verm, mode, x = "x", levels = LV2, horizontal = TRUE, point_size = 1.7) +
    ail_pointintervals(rb[rb$group == "follower", ], green, mode, x = "x", levels = LV2, horizontal = TRUE, point_size = 1.5) +
    scale_x_continuous(breaks = seq(-3, 18, 3)) +
    scale_y_discrete(limits = levels(rb$x)) +
    coord_cartesian(xlim = c(-3, 19)) +
    labs(title = "The mean lag under every definition reported",
         subtitle = "Window mean of the monthly lag, 90% (thick) and 95% (thin) process intervals (EWC); gray: 6 ± 3 months",
         x = "months", y = NULL) +
    theme_ailabor(mode) +
    labs(caption = cap("Single benchmarks use each benchmark's own scale and shorter windows (T in brackets). METR time horizons: Epoch's copy;",
                       "5 months left-censored; an aggregate lag only. Robustness rows carry no label and no multiplicity adjustment.", POST_R))
}
ail_save(fig_rob, "p8_lag_robustness", out, height = 4.6)

# ---- 4. Catch-up times: Kaplan-Meier and the hierarchical model ------------------------------------
km <- rd("km.csv")
s6 <- rd("s6.csv")
fig_catch <- function(mode) {
  kmx <- rbind(data.frame(t = 0, surv = 1), km)
  cens <- rd("km_censored.csv")
  cens$surv <- sapply(cens$t, function(x) min(kmx$surv[kmx$t <= x]))
  ar <- rd("km_atrisk.csv")
  a <- ggplot(kmx, aes(x = t, y = surv)) + geom_step(colour = ail_col(blue, mode), linewidth = ail_lw(1)) +
    geom_point(data = cens, aes(x = t, y = surv), shape = 3, size = 1.6, colour = ail_col(verm, mode)) +
    annotate("text", x = ar$t, y = -0.1, label = ar$at_risk, size = 8, size.unit = "pt", family = ail_font(),
             colour = ink_mix(mode, 0.65)) +
    annotate("text", x = 0, y = -0.2, label = "at risk", hjust = 0, size = 8, size.unit = "pt",
             family = ail_font(), colour = ink_mix(mode, 0.65)) +
    geom_hline(yintercept = 0.5, colour = ink_mix(mode, 0.5), linewidth = 0.3, linetype = "22") +
    scale_x_continuous(breaks = seq(0, 16, 4)) + scale_y_continuous(breaks = seq(0, 1, 0.25)) + coord_cartesian(ylim = c(-0.22, 1), clip = "off") +
    labs(title = "A. Unmatched records", x = "months after the record", y = "share") +
    theme_ailabor(mode)
  s6$x <- factor(paste(s6$group), levels = rev(unique(s6$group)))
  b <- ggplot() +
    ail_pointintervals(s6[s6$prior == "Mansfield prior", ], blue, mode, x = "x", levels = LV2, horizontal = TRUE, point_size = 1.4) +
    facet_wrap(~prior) +
    labs(title = "B. Hierarchical model", x = "months", y = NULL) + theme_ailabor(mode)
  b2 <- ggplot() +
    ail_pointintervals(s6[s6$prior == "Weak prior", ], verm, mode, x = "x", levels = LV2, horizontal = TRUE, point_size = 1.4) +
    facet_wrap(~prior) + labs(x = "months", y = NULL) + theme_ailabor(mode) + theme(axis.text.y = element_blank())
  (a | b | b2) + plot_layout(widths = c(1.1, 1, 0.8)) + plot_annotation(
    title = "How long open weights take to match a frontier record",
    caption = cap("A: Kaplan–Meier, 19 records (15 matched; + censored; numbers at risk below). B: frozen single-chain posterior medians, 90/95%;",
                  "Mansfield prior centered on 12 months (sd 0.42 on the log hazard); weak prior same center, sd 2.0.", POST),
    theme = theme_ailabor(mode))
}
ail_save(fig_catch, "p8_catchup", out, height = 3.6)

# ---- Plain-language figures (popsci; presentation only) -------------------------------------------
pop <- if (length(args) >= 3) args[3] else NULL
if (!is.null(pop)) {
  fig_pop_lag <- function(mode) {
    z <- lag[lag$series == "L_O", ]
    m <- ail_mode(mode)
    ggplot(z, aes(x = month, y = lag)) +
      annotate("rect", xmin = -Inf, xmax = Inf, ymin = 3, ymax = 9, fill = ail_mix(m$ink, m$paper, 0.08)) +
      annotate("text", x = as.Date("2023-12-20"), y = 8.6, hjust = 0, vjust = 1, size = 9, size.unit = "pt", family = ail_font(),
               colour = ink_mix(mode, 0.6), label = "Shaded: reference range, 3 to 9 months") +
      geom_step(colour = ail_col(blue, mode), linewidth = ail_lw(1.2)) +
      geom_hline(yintercept = mn$mean[mn$series == "L_O"], colour = ink_mix(mode, 0.55), linewidth = 0.3, linetype = "22") +
      annotate("text", x = as.Date("2024-08-15"), y = 13.2, hjust = 0, size = 10, size.unit = "pt", family = ail_font(),
               colour = ink_mix(mode, 0.7), label = sprintf("Dashed line: average over the period, %s months", num(mn$mean[1], 1))) +
      annotate("text", x = as.Date("2024-08-01"), y = 11.3, hjust = 0, size = 10, size.unit = "pt", family = ail_font(),
               colour = ink_mix(mode, 0.7), label = "July 2024: from 15 months to 2 on these scores\n(from 5 to 2 on a later version of the index)") +
      scale_x_date(breaks = seq(as.Date("2024-01-01"), as.Date("2026-07-01"), by = "6 months"), date_labels = "%b %Y") +
      scale_y_continuous(breaks = seq(0, 15, 3), limits = c(0, 15.5)) +
      labs(title = "How many months behind the best downloadable model was",
           subtitle = "Best score on a broad set of AI tests, monthly, January 2024 to October 2026",
           x = NULL, y = "months behind") +
      theme_ailabor(mode, base_size = 12)
  }
  ail_save(fig_pop_lag, "popsci_lag", pop, height = 3.8)
}
