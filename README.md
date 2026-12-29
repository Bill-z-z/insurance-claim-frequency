# Insurance Claim Frequency Model

Poisson regression on **678,013 French motor insurance policies**, written to answer two questions from a Head of Pricing:

1. **Does area matter?** Yes. Claim rates in the densest areas (E and F) are about **22–23% higher** than in rural Area A, for otherwise similar drivers and cars.
2. **Does the driver risk score (bonus-malus) work?** Yes. Every extra 10 points goes with **25.4% more claims per year** (95% CI: 24.6% to 26.1%).

![Claim rate ratios by area](results/area_rate_ratios.png)

| Area | Claims per year vs. A | 95% CI |
|---|---|---|
| B | 1.046x | 1.002–1.092 |
| C | 1.080x | 1.043–1.118 |
| D | 1.175x | 1.133–1.219 |
| E | 1.234x | 1.189–1.281 |
| F | 1.224x | 1.143–1.310 |

## Method

- **Model:** Poisson GLM with a log link on claim counts.
- **Exposure as an offset:** policies run for different lengths of time, so `log(Exposure)` enters with a fixed coefficient of 1. Coefficients then describe claims per insured year.
- **Controls:** driver age, vehicle age, vehicle power (as categories) and fuel type.
- **Left out on purpose:** `Density` (Area is derived from it) and `Region` (it would absorb part of the area effect).
- **Uncertainty:** the data is overdispersed (Pearson chi-square / df = 2.69), so intervals use HC0 robust standard errors.

## Limits

These are associations, not causal effects. With overdispersion this large, a negative binomial or quasi-Poisson model would be a sensible next check.

## Run it

```bash
pip install -r requirements.txt
python model.py    # downloads the data from OpenML and prints the results
python plot.py     # redraws the chart
```

Data: French Motor Third-Party Liability Claims (freMTPL2freq), [OpenML 41214](https://www.openml.org/d/41214).

## About

Individual coursework, Statistical Models for Data Science (ADSP 31014), University of Chicago, November 2026. AI tools helped draft the code; I checked every estimate against the model output.
