"""The two poster figures, in Italian (as printed) and English."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

from .data import MODEL_LABELS  # noqa: E402

COLOR = {"DE": "#2a78d6", "IT": "#eb6834", "FR": "#007a53"}
MARK = {"DE": "o", "IT": "s", "FR": "^"}
LABELS = list(MODEL_LABELS.values())
TEXT = {
    "it": {
        "pair": {"IT": "italiano vs tedesco", "FR": "francese vs tedesco"},
        "questions": {"DE": "quesiti in tedesco", "IT": "in italiano", "FR": "in francese"},
        "change": "Variazione (punti percentuali)",
        "ticks": ["Locali", "Inglesi"],
        "accuracy": "Accuratezza (%)",
        "condition": "",  # explained by the caption on the poster
    },
    "en": {
        "pair": {"IT": "Italian − German", "FR": "French − German"},
        "questions": {"DE": "questions in German", "IT": "in Italian", "FR": "in French"},
        "change": "Change in the gap versus German when switching\n"
        "to English instructions (percentage points)",
        "ticks": ["Question", "English"],
        "accuracy": "Accuracy (%)",
        "condition": "Instruction language (“Question” = same as the question)",
    },
}
plt.rcParams.update(
    {
        "font.family": "sans-serif",
        "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"],
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.linewidth": 1.5,
        "font.size": 24,
    }
)


def num(x: float, lang: str, sign: bool = False) -> str:
    """Format a number with one decimal and a true minus sign; decimal comma in Italian."""
    out = f"{x:{'+' if sign else ''}.1f}".replace("-", "−")
    return out.replace(".", ",") if lang == "it" else out


def change(inter: pd.DataFrame, path: Path, lang: str, w: float = 39, h: float = 12.9) -> None:
    """Change in the gap per model, with individual 95% intervals. Sizes in cm, as printed."""
    fig, ax = plt.subplots(figsize=(w / 2.54, h / 2.54))
    for i, m in enumerate(reversed(LABELS)):
        for target, dy in (("IT", 0.18), ("FR", -0.18)):
            r = inter[(inter.model == m) & (inter.language == target)].iloc[0]
            color = COLOR[target]
            ax.plot([r.ci_low, r.ci_high], [i + dy] * 2, color=color, lw=5)
            ax.plot(r.estimate, i + dy, MARK[target], color=color, ms=17, mec="white", mew=2)
            if r.estimate > 15:
                label = num(r.estimate, lang, True)
                at = (r.ci_high + 1, i + dy)
                ax.annotate(label, at, va="center", fontsize=36, weight="bold")
    ax.axvline(0, color="#333", lw=2)
    ax.set_yticks(range(5), list(reversed(LABELS)), fontsize=26)
    ax.tick_params(axis="y", length=0)
    ax.set_xlim(-11, 60)
    ax.grid(axis="x", color="#e4e3df", lw=1.5)
    ax.set_axisbelow(True)
    ax.set_xlabel(TEXT[lang]["change"])
    handles = [
        Line2D([], [], color=COLOR[x], marker=MARK[x], lw=4, ms=15, label=TEXT[lang]["pair"][x])
        for x in ("IT", "FR")
    ]
    ax.legend(handles=handles, loc="upper right", frameon=False, fontsize=26)
    fig.tight_layout(pad=0.8)
    fig.savefig(path, dpi=300)
    plt.close(fig)


def accuracy(cells: pd.DataFrame, path: Path, lang: str, w: float = 64, h: float = 13.1) -> None:
    """Accuracy per model, question language and instruction condition. Sizes in cm."""
    fig, axes = plt.subplots(1, 5, figsize=(w / 2.54, h / 2.54), sharey=True)
    for ax, m in zip(axes, LABELS, strict=True):
        # a small sideways offset keeps markers visible where languages coincide
        for target, dx, z in (("DE", -0.09, 3), ("IT", 0, 4), ("FR", 0.09, 5)):
            own = cells[(cells.model == m) & (cells.language == target)]
            s = own.set_index("condition").estimate
            ax.plot(
                [dx, 1 + dx],
                [s["local"], s["english"]],
                color=COLOR[target],
                marker=MARK[target],
                lw=3,
                ms=15,
                mec="white",
                mew=1.5,
                zorder=z,
            )
            if s["local"] < 50:
                at = (0.2, s["local"] - 2)
                ax.annotate(num(s["local"], lang) + "%", at, va="top", fontsize=26, weight="bold")
        ax.set_title(m, fontsize=26, weight="bold")
        ax.set_xticks([0, 1], TEXT[lang]["ticks"], fontsize=24)
        ax.set_xlim(-0.45, 1.4)
        ax.set_ylim(0, 100)
        ax.set_yticks(range(0, 101, 20))
        ax.grid(axis="y", color="#e4e3df", lw=1.5)
        ax.set_axisbelow(True)
    axes[0].set_ylabel(TEXT[lang]["accuracy"])
    fig.supxlabel(TEXT[lang]["condition"], fontsize=26, y=0.01)
    names = TEXT[lang]["questions"]
    handles = [
        Line2D([], [], color=COLOR[x], marker=MARK[x], lw=4, ms=15, label=names[x])
        for x in ("DE", "IT", "FR")
    ]
    fig.legend(handles=handles, loc="upper center", ncol=3, frameon=False, fontsize=26)
    fig.tight_layout(pad=0.3, rect=(0, 0.02, 1, 0.86))
    fig.savefig(path, dpi=300)
    plt.close(fig)


def draw_all(tables: dict[str, pd.DataFrame], out: Path, lang: str) -> None:
    """Write both figures for one language (``it`` or ``en``) as 300 dpi PNG files in ``out``."""
    out.mkdir(parents=True, exist_ok=True)
    change(tables["interactions"], out / f"change_{lang}.png", lang)
    accuracy(tables["cell_accuracy"], out / f"accuracy_{lang}.png", lang)
