"""Reproduces the DWTS pro-effect analysis. Run in the folder containing 2026_MCM_Problem_C_Data.csv."""

import warnings; warnings.filterwarnings("ignore")
import re, numpy as np, pandas as pd
import matplotlib.pyplot as plt
import statsmodels.formula.api as smf
from scipy import stats

URL = "http://www.contest.comap.com/undergraduate/contests/mcm/contests/2026/problems/2026_MCM_Problem_C_Data.csv"
import os
LOCAL = "2026_MCM_Problem_C_Data.csv"          # keep this file in the same folder as the notebook
raw = pd.read_csv(LOCAL if os.path.exists(LOCAL) else URL, encoding="utf-8-sig")
print(raw.shape, "| seasons", raw.season.min(), "-", raw.season.max())

# Cleaning the dataset: Pro names
def clean_pro(name):
    name = re.sub(r"\s*\(.*?\)", "", name)          # drop "(X week 9)"
    name = name.split("/")[0].strip()                # "Emma Slater/Kaitlyn..." -> Emma Slater
    return {"Maksim Chmerkoskiy": "Maksim Chmerkovskiy",
            "Val Chmerkovskiy": "Valentin Chmerkovskiy",
            "Kym Herjavec": "Kym Johnson"}.get(name, name)

df = raw.copy()
df["pro"] = df.ballroom_partner.map(clean_pro)
df["celeb_id"] = df.celebrity_name + " (S" + df.season.astype(str) + ")"

# Cleaning the dataset: Eliminated weeks, percent of max score, one row per celebrity-week
rows = []
for w in range(1, 12):
    cols = [f"week{w}_judge{j}_score" for j in range(1, 5)]
    s = df[cols].replace(0, np.nan)                  # 0 = eliminated, not a score
    n = s.notna().sum(axis=1)
    t = df[["celeb_id","celebrity_name","pro","season","celebrity_industry","placement"]].copy()
    t["week"], t["n_judges"] = w, n
    t["pct"] = np.where(n > 0, s.sum(axis=1) / (n * 10) * 100, np.nan)
    rows.append(t)
long = pd.concat(rows).dropna(subset=["pct"])

# Cleaning the dataset: Celebs with 4+ weeks, pros with 4+ seasons
long = long[long.groupby("celeb_id").week.transform("count") >= 4]          # >= 4 weeks
seasons_per_pro = long.groupby("pro").season.nunique()
long = long[long.pro.isin(seasons_per_pro[seasons_per_pro >= 4].index)]    # pros with >= 4 seasons
long = long.reset_index(drop=True)
long["wk"]       = (long.week - 1) / 5      # weeks since week 1, in units of 5 weeks (keeps the model well-scaled)
long["season_c"] = (long.season - long.season.mean()) / 10

print(f"{len(long):,} celebrity-weeks | {long.celeb_id.nunique()} celebrities | {long.pro.nunique()} pros")
print(f"{(long.pct > 100).sum()} weekly scores above 100% (bonus points)")

# Save the cleaned dataset
long.to_csv("dwts_clean_dataset.csv", index=False)

# FIGURE 1: Average score by week
fig, ax = plt.subplots(figsize=(6, 3.5))
long.groupby("week").pct.mean().plot(marker="o", ax=ax, color="#2a6f97")
ax.set(xlabel="Week", ylabel="Mean judges' score (% of max)", title="Scores rise over a season on average")
ax.grid(alpha=.3); plt.tight_layout(); plt.savefig("fig1_weekly_mean_score.png", dpi=150, bbox_inches="tight"); plt.close()

F  = "pct ~ wk + season_c"
VC = {"celeb": "0 + C(celeb_id)"}
fit = lambda f, re, vc, d=long: smf.mixedlm(f, d, groups="pro", re_formula=re, vc_formula=vc).fit(method="powell", reml=True, maxiter=2000)

m_celeb = smf.mixedlm(F, long, groups="celeb_id").fit(method="powell", reml=True)  # celebrity only
m_level = fit(F, "1", VC)       # + pro level
m_full  = fit(F, "~wk", VC)     # + pro level and growth

print(m_full.summary().tables[1])


def lrt(small, big, df):
    stat = 2 * (big.llf - small.llf); return stat, stats.chi2.sf(stat, df)

for name, a, b, d in [("Pro level effect", m_celeb, m_level, 1), ("Pro growth effect", m_level, m_full, 2)]:
    s, p = lrt(a, b, d); print(f"{name:18s} LR = {s:5.1f}   p = {p:.1e}")

#FIGURE 2: Variance
G = m_full.cov_re.values; v_celeb = m_full.vcomp[0]; v_resid = m_full.scale

# Pro variance depends on the week: level variance + growth differences that accumulate over the season
weeks = np.arange(1, 12); w = (weeks - 1) / 5
v_pro = G[0, 0] + 2 * w * G[0, 1] + w**2 * G[1, 1]
total = v_pro + v_celeb + v_resid
by_week = pd.DataFrame({"Pro": v_pro/total, "Celebrity": v_celeb/total, "Week-to-week noise": v_resid/total}, index=weeks)

# Season-wide share: average over the weeks actually observed (weighted by number of scores)
n_w = long.groupby("week").size().reindex(weeks).values
season = (by_week.mul(n_w, axis=0).sum() / n_w.sum())

fig, axes = plt.subplots(1, 2, figsize=(12, 4), gridspec_kw={"width_ratios": [1, 2]})
cols = ["#e07a5f", "#2a6f97", "#b8b8b8"]
bars = axes[0].bar(season.index, season.values*100, color=cols)
for b, v in zip(bars, season.values): axes[0].text(b.get_x()+b.get_width()/2, v*100+1, f"{v:.0%}", ha="center")
axes[0].set(ylabel="% of score variance", title="Whole season (weighted average)", ylim=(0, 60))
axes[0].tick_params(axis="x", labelsize=8)

axes[1].stackplot(weeks, (by_week.T*100).values, labels=by_week.columns, colors=cols, alpha=.9)
axes[1].set(xlabel="Week", ylabel="% of score variance", title="How the split changes through the season", xlim=(1, 11), ylim=(0, 100))
axes[1].set_xticks(weeks); axes[1].legend(loc="upper left", fontsize=8)
for ax in axes: ax.spines[["top","right"]].set_visible(False)
plt.tight_layout(); plt.savefig("fig2_variance_share.png", dpi=150, bbox_inches="tight"); plt.close()

#FIGURE 3: Level and growth effect
print(f"Average improvement: {m_full.fe_params['wk']/5:.2f} points/week")
print(f"Pro growth varies with SD = {np.sqrt(G[1,1])/5:.2f} points/week around that average")

# Pro effects: estimate each pro's level and growth, with 95% intervals
fe, effect_rows = m_full.fe_params, []
for pro, g in long.groupby("pro"):
    Z = np.column_stack([np.ones(len(g)), g.wk])
    D = pd.get_dummies(g.celeb_id).values.astype(float)
    V = Z @ G @ Z.T + v_celeb * D @ D.T + v_resid * np.eye(len(g))
    r = g.pct.values - (fe["Intercept"] + fe["wk"]*g.wk.values + fe["season_c"]*g.season_c.values)
    Vi = np.linalg.inv(V)
    b, cov = G @ Z.T @ Vi @ r, G - G @ Z.T @ Vi @ Z @ G
    effect_rows.append(dict(pro=pro, seasons=g.season.nunique(),
                            level=b[0], level_se=np.sqrt(cov[0,0]),
                            growth=b[1]/5, growth_se=np.sqrt(cov[1,1])/5))
eff = pd.DataFrame(effect_rows)
for k in ["level", "growth"]:
    eff[k+"_lo"] = eff[k] - 1.96*eff[k+"_se"]; eff[k+"_hi"] = eff[k] + 1.96*eff[k+"_se"]
    eff[k+"_reliable"] = (eff[k+"_lo"] > 0) | (eff[k+"_hi"] < 0)
eff = eff.sort_values("level", ascending=False).reset_index(drop=True)
eff.round(3).to_csv("pro_effects.csv", index=False)

def caterpillar(ax, d, k, title, xlabel):
    d = d.sort_values(k)
    y = np.arange(len(d))
    col = np.where(d[k+"_reliable"], "#e07a5f", "#8d99ae")
    ax.hlines(y, d[k+"_lo"], d[k+"_hi"], color=col, lw=1.5)
    ax.scatter(d[k], y, color=col, zorder=3)
    ax.axvline(0, color="k", lw=.8, ls="--")
    ax.set_yticks(y); ax.set_yticklabels(d.pro, fontsize=8)
    ax.set(title=title, xlabel=xlabel); ax.grid(axis="x", alpha=.3)

fig, axes = plt.subplots(1, 2, figsize=(12, 7))
caterpillar(axes[0], eff, "level",  "Level effect",  "Points above the average celebrity (of 100)")
caterpillar(axes[1], eff, "growth", "Growth effect", "Extra points gained per week")
fig.suptitle("Pro effects with 95% intervals (orange = interval excludes 0)", y=1.0)
plt.tight_layout(); plt.savefig("fig3_pro_effects.png", dpi=150, bbox_inches="tight"); plt.close()

print("Reliable LEVEL effects:\n", eff[eff.level_reliable][["pro","level","level_lo","level_hi"]].round(1).to_string(index=False))
print("\nReliable GROWTH effects:\n", eff[eff.growth_reliable][["pro","growth","growth_lo","growth_hi"]].round(2).to_string(index=False))
print("\nCorrelation between pro level and growth:", round(eff.level.corr(eff.growth), 2))

# Robustness check: drop scores above 100% (bonus points)
m_cap = fit(F, "~wk", VC, long[long.pct <= 100])
variants = {"Baseline": m_full, "Drop scores > 100%": m_cap}
out = []
for name, m in variants.items():
    g_, vc_, ve_ = m.cov_re.values, m.vcomp[0], m.scale; t = g_[0,0] + vc_ + ve_
    out.append(dict(model=name, pro_share_week1=g_[0,0]/t, celeb_share_week1=vc_/t, noise_share_week1=ve_/t, pro_growth_sd_per_wk=np.sqrt(g_[1,1])/5))
print(pd.DataFrame(out).round(3).to_string(index=False))
