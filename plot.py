"""Draw results/area_rate_ratios.png from results/area_rate_ratios.csv."""
import matplotlib.pyplot as plt
import pandas as pd

d = pd.read_csv("results/area_rate_ratios.csv")
fig, ax = plt.subplots(figsize=(7, 3.4))
ax.errorbar(d.estimate, d.area, xerr=[d.estimate - d.ci_low, d.ci_high - d.estimate],
            fmt="o", color="#1f4e79", capsize=3)
ax.axvline(1, color="gray", lw=1, ls="--")
for x, y in zip(d.ci_high, d.area):
    ax.text(x + 0.008, y, f"{d.set_index('area').estimate[y]:.2f}x", va="center", fontsize=9)
ax.set_xlim(0.98, 1.37)
ax.invert_yaxis()
ax.set_xlabel("Claims per insured year compared with rural Area A (95% CI)")
ax.set_ylabel("Area")
ax.set_title("Claim rates rise with population density, then level off", loc="left", fontsize=11)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig("results/area_rate_ratios.png", dpi=160)
