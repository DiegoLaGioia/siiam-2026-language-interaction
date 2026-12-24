"""All estimates for the poster, with the item as the inferential unit.

Index convention for ``DatasetA.cube`` and every derived array:
model ``m`` in ``MODELS``, language ``l`` in ``LANGS`` (DE, FR, IT), condition ``c`` in
``CONDITIONS`` (local, english). Accuracies and gaps are in percentage points.

Definitions:
    gap[m, l, c] = acc[m, l, c] - acc[m, DE, c]                 (l = FR or IT)
    did[m, l]    = gap[m, l, english] - gap[m, l, local]
                 = Δ_l - Δ_DE, with Δ_x = acc[m, x, english] - acc[m, x, local]

In the local condition each language gets instructions in its own language, so the
German reference itself moves between conditions; the decomposition reports Δ_l and
Δ_DE separately.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from . import stats
from .data import CONDITIONS, LANGS, MODEL_LABELS, MODELS, N_ITEMS, DatasetA, load_dataset_b

SEED = 20260813
DE, FR, IT = 0, 1, 2
LOCAL, ENGLISH = 0, 1
TARGETS = {"FR": FR, "IT": IT}
CONDITION_LABELS = {"local": "Instructions in question language", "english": "English instructions"}
# Model–language pairs with a large interaction, examined in the exploratory analyses
COLLAPSES = (("llama33-70b", "IT"), ("llama31-405b", "FR"))


@dataclass
class Results:
    """Result tables by name, plus the headline numbers written to ``summary.json``."""

    tables: dict[str, pd.DataFrame] = field(default_factory=dict)
    summary: dict = field(default_factory=dict)


def _gap(acc: np.ndarray) -> np.ndarray:
    """``acc[..., l, c]`` -> ``gap[..., l, c]`` relative to German."""
    return acc - acc[..., DE : DE + 1, :]


def _did(acc: np.ndarray) -> np.ndarray:
    """Change in the gap versus German when switching from local to English instructions."""
    gap = _gap(acc)
    return gap[..., ENGLISH] - gap[..., LOCAL]


def _row_ci(est: float, boot: np.ndarray) -> dict:
    """Point estimate with its 95% percentile interval, as columns of a result row."""
    lo, hi = stats.ci(boot)
    return {"estimate": float(est), "ci_low": float(lo), "ci_high": float(hi)}


def run(
    data: DatasetA, reps: int = 1_000_000, hier_reps: int = 10_000, seed: int = SEED
) -> Results:
    """Compute every table and the summary from Dataset A and the aggregates of Dataset B.

    One set of item weights is shared by all models, languages and conditions, so contrasts
    between them keep the covariance due to answering the same items.

    Args:
        data: Validated Dataset A.
        reps: Item bootstrap repetitions.
        hier_reps: Repetitions of the hierarchical bootstrap, a sensitivity analysis.
        seed: Seed of the single random generator used by all resampling steps.

    Returns:
        The tables and the summary; estimates and intervals are in percentage points.
    """
    rng = np.random.default_rng(seed)
    res = Results()

    x = data.cube.reshape(N_ITEMS, -1) * 100
    w = stats.item_weights(rng, N_ITEMS, reps)
    shape = data.cube.shape[1:]
    acc = x.mean(axis=0).reshape(shape)
    acc_b = (w @ x).reshape((reps, *shape))
    gap, gap_b = _gap(acc), _gap(acc_b)
    did, did_b = _did(acc), _did(acc_b)

    res.tables["cell_accuracy"] = pd.DataFrame(
        {
            "model": MODEL_LABELS[m],
            "language": lang,
            "condition": c,
            **_row_ci(acc[i, j, k], acc_b[:, i, j, k]),
        }
        for i, m in enumerate(MODELS)
        for j, lang in enumerate(LANGS)
        for k, c in enumerate(CONDITIONS)
    )
    res.tables["gaps"] = pd.DataFrame(
        {
            "model": MODEL_LABELS[m],
            "language": lang,
            "condition": c,
            **_row_ci(gap[i, j, k], gap_b[:, i, j, k]),
        }
        for i, m in enumerate(MODELS)
        for lang, j in TARGETS.items()
        for k, c in enumerate(CONDITIONS)
    )

    rows = []
    for i, m in enumerate(MODELS):
        for lang, j in TARGETS.items():
            d_lang = acc[i, j, ENGLISH] - acc[i, j, LOCAL]
            d_de = acc[i, DE, ENGLISH] - acc[i, DE, LOCAL]
            lo_l, hi_l = stats.ci(acc_b[:, i, j, ENGLISH] - acc_b[:, i, j, LOCAL])
            lo_d, hi_d = stats.ci(acc_b[:, i, DE, ENGLISH] - acc_b[:, i, DE, LOCAL])
            rows.append(
                {
                    "model": MODEL_LABELS[m],
                    "language": lang,
                    **_row_ci(did[i, j], did_b[:, i, j]),
                    "delta_language": d_lang,
                    "delta_language_ci_low": lo_l,
                    "delta_language_ci_high": hi_l,
                    "delta_german": d_de,
                    "delta_german_ci_low": lo_d,
                    "delta_german_ci_high": hi_d,
                }
            )
    res.tables["interactions"] = pd.DataFrame(rows)

    # Equal-weight means over models, CIs from the joint item bootstrap
    keep_all = np.arange(len(MODELS))
    keep_no33 = np.array([i for i, m in enumerate(MODELS) if m != "llama33-70b"])
    rows = []
    for subset, idx in (("all five models", keep_all), ("excluding Llama 3.3 70B", keep_no33)):
        for lang, j in TARGETS.items():
            for k, c in enumerate(CONDITIONS):
                rows.append(
                    {
                        "subset": subset,
                        "quantity": f"{lang}-DE gap, {c}",
                        **_row_ci(gap[idx, j, k].mean(), gap_b[:, idx, j, k].mean(axis=1)),
                    }
                )
            both, both_b = gap[idx, j].mean(), gap_b[:, idx, j].mean(axis=(1, 2))
            rows.append(
                {
                    "subset": subset,
                    "quantity": f"{lang}-DE gap, both conditions",
                    **_row_ci(both, both_b),
                }
            )
            rows.append(
                {
                    "subset": subset,
                    "quantity": f"{lang} interaction",
                    **_row_ci(did[idx, j].mean(), did_b[:, idx, j].mean(axis=1)),
                }
            )
    res.tables["model_means"] = pd.DataFrame(rows)

    # Dependence-aware tests: Wald with the joint bootstrap covariance (replaces Cochran's Q)
    k_eq = stats.equality_contrast(len(MODELS))
    rows = []
    for lang, j in TARGETS.items():
        for k, c in enumerate(CONDITIONS):
            rows.append(
                {
                    "language": lang,
                    "hypothesis": f"gap equal across models ({c})",
                    **stats.wald(gap[:, j, k], gap_b[:, :, j, k], k_eq),
                }
            )
        rows.append(
            {
                "language": lang,
                "hypothesis": "no interaction in any model",
                **stats.wald(did[:, j], did_b[:, :, j]),
            }
        )
        rows.append(
            {
                "language": lang,
                "hypothesis": "interaction equal across models",
                **stats.wald(did[:, j], did_b[:, :, j], k_eq),
            }
        )
        extreme = int(np.argmax(np.abs(did[:, j])))
        rest = np.array([i for i in range(len(MODELS)) if i != extreme])
        excluded = MODEL_LABELS[MODELS[extreme]]
        rows.append(
            {
                "language": lang,
                "hypothesis": f"interaction equal across models except {excluded} (post hoc)",
                **stats.wald(did[rest, j], did_b[:, rest, j], stats.equality_contrast(len(rest))),
            }
        )
    res.tables["tests"] = pd.DataFrame(rows)

    # Post hoc: within each model, Italian interaction minus French interaction
    res.tables["language_contrast"] = pd.DataFrame(
        {
            "model": MODEL_LABELS[m],
            "quantity": "IT interaction minus FR interaction (post hoc)",
            **_row_ci(did[i, IT] - did[i, FR], did_b[:, i, IT] - did_b[:, i, FR]),
        }
        for i, m in enumerate(MODELS)
    )

    res.tables["hierarchical_bootstrap"] = _hierarchical(data, rng, hier_reps, did, gap)
    res.tables["answer_type"], res.tables["multiple_response_items"] = _answer_type(data, rng, reps)
    res.tables["sample_size"] = _sample_size(data)
    res.tables["legacy_fixed_effect"] = _legacy(data)

    b = load_dataset_b()
    res.tables["dataset_b"] = b

    def find(table: str, **kw) -> pd.Series:
        t = res.tables[table]
        mask = np.logical_and.reduce([t[k] == v for k, v in kw.items()])
        return t[mask].iloc[0]

    res.summary = {
        "seed": seed,
        "item_bootstrap_reps": reps,
        "hierarchical_bootstrap_reps": hier_reps,
        "llama33_it_interaction": find("interactions", model="Llama 3.3 70B", language="IT")[
            ["estimate", "ci_low", "ci_high", "delta_language", "delta_german"]
        ].to_dict(),
        "llama405_fr_interaction": find("interactions", model="Llama 3.1 405B", language="FR")[
            ["estimate", "ci_low", "ci_high", "delta_language", "delta_german"]
        ].to_dict(),
        "it_gap_english_mean": find(
            "model_means", subset="all five models", quantity="IT-DE gap, english"
        )[["estimate", "ci_low", "ci_high"]].to_dict(),
        "it_gap_both_mean": find(
            "model_means", subset="all five models", quantity="IT-DE gap, both conditions"
        )["estimate"],
        "it_gap_both_mean_no_llama33": find(
            "model_means", subset="excluding Llama 3.3 70B", quantity="IT-DE gap, both conditions"
        )["estimate"],
        "tests": res.tables["tests"].to_dict(orient="records"),
        "dataset_b": {
            "mean_gap": float(b["gap_it_minus_es"].mean()),
            "min_gap": float(b["gap_it_minus_es"].min()),
            "max_gap": float(b["gap_it_minus_es"].max()),
            "note": "rounded aggregate accuracies only: descriptive, no inferential pooling",
        },
    }
    return res


def _hierarchical(data: DatasetA, rng, reps: int, did: np.ndarray, gap: np.ndarray) -> pd.DataFrame:
    """Sensitivity analysis: resample items, then runs within item × condition.

    Conservative: resampling runs within resampled items counts part of the within-item
    variance twice. Run indices are shared by the three languages although the calls were
    separate. Not used for any number on the poster.
    """
    rows = []
    chunk = 250
    for i, m in enumerate(MODELS):
        arr = data.runs[:, i].transpose(0, 2, 3, 1) * 100  # item, condition, run, language
        n_items, n_cond, n_runs, _ = arr.shape
        acc = []
        for start in range(0, reps, chunk):
            n = min(chunk, reps - start)
            items = rng.integers(0, n_items, size=(n, n_items))
            runs = rng.integers(0, n_runs, size=(n, n_items, n_cond, n_runs))
            sel = arr[items[:, :, None, None], np.arange(n_cond)[None, None, :, None], runs]
            acc.append(sel.mean(axis=(1, 3)))  # -> n, condition, language
        acc_b = np.concatenate(acc).transpose(0, 2, 1)[:, None]  # reps, 1, language, condition
        gap_b, did_b = _gap(acc_b)[:, 0], _did(acc_b)[:, 0]
        for lang, j in TARGETS.items():
            for label, est, boot in (
                ("gap, local", gap[i, j, LOCAL], gap_b[:, j, LOCAL]),
                ("gap, english", gap[i, j, ENGLISH], gap_b[:, j, ENGLISH]),
                ("interaction", did[i, j], did_b[:, j]),
            ):
                rows.append(
                    {
                        "model": MODEL_LABELS[m],
                        "language": lang,
                        "quantity": label,
                        **_row_ci(est, boot),
                    }
                )
    return pd.DataFrame(rows)


def _answer_type(data: DatasetA, rng, reps: int) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Exploratory: local-condition gap and interaction by answer type (106 single vs 8 multiple).

    Single-response items were scored by exact string match after cleaning, multiple-response
    items after removing punctuation and whitespace. Answer type is confounded with content,
    difficulty and question set (7 of the 8 multiple-response items come from set 1), so this
    cannot isolate the scoring rule. The two strata are resampled separately.
    """
    multi = data.multiple_response
    cube = data.cube * 100
    w_single = stats.item_weights(rng, int((~multi).sum()), reps)
    w_multi = stats.item_weights(rng, int(multi.sum()), reps)
    rows, detail = [], []
    for i, m in enumerate(MODELS):
        for lang, j in TARGETS.items():
            g = cube[:, i, j, LOCAL] - cube[:, i, DE, LOCAL]
            gs, gm = g[~multi], g[multi]
            bs, bm = w_single @ gs, w_multi @ gm
            loo = np.array([np.delete(gm, k).mean() for k in range(len(gm))])
            d = (cube[:, i, j, ENGLISH] - cube[:, i, DE, ENGLISH]) - g
            ds, dm = d[~multi], d[multi]
            rows.append(
                {
                    "model": MODEL_LABELS[m],
                    "language": lang,
                    "single_n": len(gs),
                    **{f"single_{k}": v for k, v in _row_ci(gs.mean(), bs).items()},
                    "multiple_n": len(gm),
                    **{f"multiple_{k}": v for k, v in _row_ci(gm.mean(), bm).items()},
                    **{
                        f"difference_{k}": v
                        for k, v in _row_ci(gm.mean() - gs.mean(), bm - bs).items()
                    },
                    "multiple_leave_one_out_min": loo.min(),
                    "multiple_leave_one_out_max": loo.max(),
                    **{
                        f"single_interaction_{k}": v
                        for k, v in _row_ci(ds.mean(), w_single @ ds).items()
                    },
                    **{
                        f"multiple_interaction_{k}": v
                        for k, v in _row_ci(dm.mean(), w_multi @ dm).items()
                    },
                    "collapse_pair": (m, lang) in COLLAPSES,
                }
            )
            if (m, lang) in COLLAPSES:
                for k in np.flatnonzero(multi):
                    detail.append(
                        {
                            "model": MODEL_LABELS[m],
                            "language": lang,
                            "item": data.item_ids[k],
                            "DE_local": cube[k, i, DE, LOCAL],
                            "target_local": cube[k, i, j, LOCAL],
                            "DE_english": cube[k, i, DE, ENGLISH],
                            "target_english": cube[k, i, j, ENGLISH],
                        }
                    )
    return pd.DataFrame(rows), pd.DataFrame(detail)


def _sample_size(data: DatasetA) -> pd.DataFrame:
    """Items needed for a 95% CI half-width of 5 or 3 pp on the IT-DE gap of one configuration."""
    g = (data.cube[:, :, IT] - data.cube[:, :, DE]) * 100  # item, model, condition
    rows = []
    for i, m in enumerate(MODELS):
        for k, c in enumerate(CONDITIONS):
            sd = g[:, i, k].std(ddof=1)
            rows.append(
                {
                    "model": MODEL_LABELS[m],
                    "condition": c,
                    "item_sd": sd,
                    "items_for_5pp": int(np.ceil((1.96 * sd / 5) ** 2)),
                    "items_for_3pp": int(np.ceil((1.96 * sd / 3) ** 2)),
                }
            )
    return pd.DataFrame(rows)


def _legacy(data: DatasetA) -> pd.DataFrame:
    """Fixed-effect pooling with Cochran's Q and I², with analytic standard errors.

    Compared with the submitted abstract in docs/ERRATA.md; not used for the poster.
    """
    g = (data.cube[:, :, IT] - data.cube[:, :, DE]) * 100  # item, model, condition
    rows = []
    for label, gi in (
        ("local", g[:, :, LOCAL]),
        ("english", g[:, :, ENGLISH]),
        ("both conditions", g.mean(axis=2)),
    ):
        ses = gi.std(axis=0, ddof=1) / np.sqrt(N_ITEMS)
        rows.append(
            {
                "condition": label,
                "equal_weight_mean": gi.mean(),
                **stats.fixed_effect(gi.mean(axis=0), ses),
            }
        )
    return pd.DataFrame(rows)
