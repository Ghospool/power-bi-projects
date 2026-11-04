## Precision-ag adoption ~ crop mix, with province fixed effects
## Data: data/FactCD.csv (198 census divisions, Census of Agriculture 2021)
## Run from the repo root:  Rscript r/precision_ag_regression.R
pkgs <- c("dplyr", "broom", "car", "ggplot2")
miss <- pkgs[!pkgs %in% rownames(installed.packages())]
if (length(miss)) install.packages(miss, repos = "https://cloud.r-project.org")
library(dplyr); library(broom); library(car); library(ggplot2)

df <- read.csv("data/FactCD.csv") %>%
  rename(province = Province) %>%
  mutate(
    # composite adoption = mean of GIS-mapping and variable-rate shares (% of farms)
    adoption_rate = 100 * (GISFarms + VariableRateFarms) / (2 * TotalFarms),
    grain_share   = 100 * GrainFarms / TotalFarms,
    supply_share  = 100 * (DairyFarms + PoultryFarms) / TotalFarms
  )
stopifnot(nrow(df) == 198, !anyNA(df$adoption_rate))

m0 <- lm(adoption_rate ~ grain_share + supply_share, data = df)
m1 <- lm(adoption_rate ~ grain_share + supply_share + factor(province), data = df)
print(summary(m0)); print(summary(m1))

comparison <- bind_rows(
  tidy(m0) %>% filter(term == "grain_share") %>% mutate(model = "Baseline (no FE)"),
  tidy(m1) %>% filter(term == "grain_share") %>% mutate(model = "Province FE")
) %>% select(model, term, estimate, std.error, statistic, p.value)
print(comparison)
print(anova(m0, m1))
print(vif(m1))

fit <- data.frame(model = c("Baseline", "Province FE"),
  r_squared = c(summary(m0)$r.squared, summary(m1)$r.squared),
  adj_r2 = c(summary(m0)$adj.r.squared, summary(m1)$adj.r.squared),
  aic = c(AIC(m0), AIC(m1)), n = c(nobs(m0), nobs(m1)))
print(fit)

p <- ggplot(df, aes(grain_share, adoption_rate, colour = province)) +
  geom_point(alpha = .6, size = 2) + geom_smooth(method = "lm", se = FALSE, linewidth = .8) +
  labs(title = "Grain share vs. precision-ag adoption, by province",
       x = "Share of farms that are oilseed/grain (%)", y = "Precision-ag adoption rate (%)") +
  theme_minimal(base_size = 11)
dir.create("r/outputs", showWarnings = FALSE)
ggsave("images/precision_ag_by_province.png", p, width = 10, height = 6.5, dpi = 150)
write.csv(comparison, "r/outputs/grain_share_fe_comparison.csv", row.names = FALSE)
write.csv(fit, "r/outputs/model_fit_comparison.csv", row.names = FALSE)
