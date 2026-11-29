"""Figures du rapport LaTeX (2 graphiques)."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path

OUT = Path(__file__).resolve().parent
plt.rcParams.update({"font.size": 11, "figure.dpi": 150})

# --- Figure 1 : F1 et PR-AUC des trois systemes ---
sys_names = ["Baseline\nIsolation Forest", "LSTM\n(échantillon 300k)", "LSTM\n(jeu complet)"]
f1 = [0.2962, 0.3517, 0.4306]
pr_auc = [0.0350, 0.2318, 0.9992]

fig, ax = plt.subplots(figsize=(7.2, 3.6))
x = range(len(sys_names))
w = 0.36
b1 = ax.bar([i - w / 2 for i in x], f1, w, label="F1", color="#4C72B0")
b2 = ax.bar([i + w / 2 for i in x], pr_auc, w, label="PR-AUC", color="#DD8452")
ax.bar_label(b1, fmt="%.3f", padding=2, fontsize=9)
ax.bar_label(b2, fmt="%.3f", padding=2, fontsize=9)
ax.set_xticks(list(x))
ax.set_xticklabels(sys_names)
ax.set_ylim(0, 1.15)
ax.set_ylabel("score")
ax.set_title("A1 — Détection : comparaison avec la baseline")
ax.legend(loc="upper left")
ax.grid(axis="y", alpha=0.3)
fig.tight_layout()
fig.savefig(OUT / "fig1_detection.pdf")

# --- Figure 2 : temps Spark selon le volume ---
vol_m = [1.0, 5.0, 11.18]   # millions de lignes
sec = [708.6, 3289.3, 4401.6]

fig, ax = plt.subplots(figsize=(7.2, 3.4))
ax.plot(vol_m, sec, "o-", color="#C44E52", linewidth=2, markersize=8)
for v, s in zip(vol_m, sec):
    ax.annotate(f"{s:.0f} s", (v, s), textcoords="offset points", xytext=(0, 10), ha="center")
ax.set_xlabel("volume traité (millions de lignes)")
ax.set_ylabel("temps Spark (secondes)")
ax.set_title("A2 — Temps de traitement selon le volume")
ax.set_xticks(vol_m)
ax.set_xticklabels(["1 M", "5 M", "11,2 M"])
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(OUT / "fig2_a2.pdf")

print("figures ecrites :", OUT / "fig1_detection.pdf", "et", OUT / "fig2_a2.pdf")
