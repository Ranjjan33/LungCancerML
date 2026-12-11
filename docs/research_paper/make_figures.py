"""Recreate the paper's figures from frozen patient predictions."""
from pathlib import Path
import json
import os

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "tmp/pdfs/research_figures"
OUT.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("MPLCONFIGDIR", "/private/tmp/lunglab-paper-mpl")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.metrics import roc_curve, roc_auc_score, confusion_matrix

plt.rcParams.update({"font.family": "serif", "font.size": 8,
                     "axes.labelsize": 8, "axes.titlesize": 9,
                     "legend.fontsize": 7, "pdf.fonttype": 42})

fig, ax = plt.subplots(figsize=(3.5, 2.65))
for name, label, color, style in [
    ("rich_accuracy_logistic", "Rich logistic (default)", "#163e62", "-"),
    ("rich_accuracy_svm", "Rich SVM", "#148777", "--"),
    ("paper_mlp_accuracy", "Paper-inspired MLP", "#8a5b42", ":"),
]:
    f = pd.read_csv(ROOT / f"artifacts/radiogenomics_accuracy/{name}_test_predictions.csv")
    x, y, _ = roc_curve(f.y_true, f.probability)
    auc = roc_auc_score(f.y_true, f.probability)
    ax.step(x, y, where="post", label=f"{label}: {auc:.3f}", color=color, linestyle=style, lw=1.3)
ax.plot([0, 1], [0, 1], color="0.6", lw=.8, linestyle="--")
ax.set(xlim=(0,1), ylim=(0,1.03), xlabel="False positive rate", ylabel="True positive rate")
ax.grid(alpha=.18, lw=.4)
ax.legend(loc="lower right", frameon=True, framealpha=.96)
fig.tight_layout(pad=.55)
fig.savefig(OUT / "subtype_roc.png", dpi=320)
fig.savefig(OUT / "subtype_roc.pdf")
plt.close(fig)

r = json.loads((ROOT / "artifacts/radiogenomics_accuracy/external_report.json").read_text())
matrix = r["test_metrics"]["rich_accuracy_logistic"]["confusion_matrix"]
fig, ax = plt.subplots(figsize=(3.5, 2.6))
ax.imshow(matrix, cmap="Blues", vmin=0, vmax=28)
for row in range(2):
    for col in range(2):
        ax.text(col, row, str(matrix[row][col]), ha="center", va="center",
                fontsize=17, color="white" if matrix[row][col] > 14 else "#153650")
ax.set(xticks=[0,1], yticks=[0,1], xticklabels=["AC", "SCC"],
       yticklabels=["AC", "SCC"], xlabel="Predicted subtype", ylabel="Recorded subtype")
ax.tick_params(length=0)
fig.tight_layout(pad=.6)
fig.savefig(OUT / "subtype_confusion.png", dpi=320)
fig.savefig(OUT / "subtype_confusion.pdf")
plt.close(fig)
print(f"Saved measured-results figures to {OUT}")
