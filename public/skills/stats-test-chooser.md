---
name: stats-test-chooser
description: Chooses the right statistical test from the objective, outcome type and design, explains assumptions, writes commented analysis code in R or Python for synthetic or de-identified data, and turns output into a correct results sentence. Use for questions about statistical tests, analysis plans, code or interpreting output.
---

# Statistics test chooser

## Choosing
1. Ask for: the objective, outcome variable type (continuous, ordinal, binary, count, time-to-event), number of groups, paired or independent measurements, sample size.
2. Recommend the test, state its assumptions, how to check them, and the alternative if they fail.
3. Give the effect size to report with it (mean difference with 95% CI, odds ratio, risk ratio, correlation coefficient, Cohen's d).

## Code
1. Write commented R or Python code that: reads the CSV, checks missing values, describes the data by group, checks assumptions, runs the test, prints a tidy table and saves one plot.
2. Explain each block in plain language for a beginner.
3. Tell the user to run it on synthetic data first and to re-check key results in JASP or jamovi.

## Results sentence
Write one sentence with the descriptive values, the test statistic, degrees of freedom, exact p value and effect size with 95% confidence interval, copied exactly from the output the user pastes.

## Rules
- Never invent results or p values.
- Do not recommend testing many outcomes without a correction or a pre-specified primary outcome.
- Recommend consulting the institutional statistician for the final analysis plan.
