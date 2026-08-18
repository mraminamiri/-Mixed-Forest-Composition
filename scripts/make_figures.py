from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
FIGURES = ROOT / "figures"
FIGURES.mkdir(exist_ok=True)

# 1) XGBoost transfer penalty by zone
xgb = pd.read_csv(RESULTS / "xgb_transfer_deltas.csv")
fig, ax = plt.subplots(figsize=(8, 5.2))
ax.axhline(0, linewidth=1)
ax.plot(xgb["Zone"], xgb["Delta_PR_AUC"], marker="o", label="Δ PR-AUC")
ax.plot(xgb["Zone"], xgb["Delta_F1"], marker="s", label="Δ F1")
ax.set_title("Geographic Transfer Penalty (XGBoost)")
ax.set_xlabel("Geographic zone")
ax.set_ylabel("Unseen - Seen")
ax.set_xticks(xgb["Zone"])
ax.legend()
fig.tight_layout()
fig.savefig(FIGURES / "xgb_transfer_penalty.png", dpi=180)
plt.close(fig)

# 2) Calibration deterioration by zone
cal = pd.read_csv(RESULTS / "calibration_deltas.csv")
fig, ax = plt.subplots(figsize=(8, 5.2))
ax.axhline(0, linewidth=1)
ax.plot(cal["Zone"], cal["Delta_Brier"], marker="o", label="Δ Brier")
ax.plot(cal["Zone"], cal["Delta_ECE"], marker="s", label="Δ Adaptive ECE")
ax.set_title("Calibration Deterioration Under Geographic Transfer")
ax.set_xlabel("Geographic zone")
ax.set_ylabel("Unseen - Seen")
ax.set_xticks(cal["Zone"])
ax.legend()
fig.tight_layout()
fig.savefig(FIGURES / "calibration_deterioration.png", dpi=180)
plt.close(fig)

# 3) Mean transfer penalty across model families
rob = pd.read_csv(RESULTS / "model_family_robustness.csv")
extra = pd.DataFrame(
    {
        "Model": ["XGBoost"] * len(xgb),
        "Delta_PR_AUC": xgb["Delta_PR_AUC"].to_numpy(),
        "Delta_F1": xgb["Delta_F1"].to_numpy(),
    }
)
rob2 = pd.concat(
    [extra, rob[["Model", "Delta_PR_AUC", "Delta_F1"]]], ignore_index=True
)
order = ["XGBoost", "CatBoost", "Logistic"]
mean_penalty = rob2.groupby("Model")[["Delta_PR_AUC", "Delta_F1"]].mean().loc[order]
mean_penalty = mean_penalty.rename(columns={"Delta_PR_AUC": "Mean Δ PR-AUC", "Delta_F1": "Mean Δ F1"})

fig, ax = plt.subplots(figsize=(8, 5.2))
mean_penalty.plot(kind="bar", ax=ax)
ax.axhline(0, linewidth=1, label="_nolegend_")
ax.set_title("Transfer Penalty Across Model Families")
ax.set_xlabel("")
ax.set_ylabel("Unseen - Seen")
ax.legend()
ax.tick_params(axis="x", rotation=0)
fig.tight_layout()
fig.savefig(FIGURES / "model_family_robustness.png", dpi=180)
plt.close(fig)

print(f"Saved figures to: {FIGURES}")
