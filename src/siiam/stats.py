"""Resampling and test helpers."""

from __future__ import annotations

import numpy as np
from scipy import stats


def item_weights(rng: np.random.Generator, n_items: int, reps: int) -> np.ndarray:
    """Bootstrap weights over items, shape ``(reps, n_items)``, rows summing to 1.

    Every statistic in the analysis is a mean over items, so one weight matrix applied to
    all of them resamples the same items jointly across models, languages and conditions
    and preserves their covariance.
    """
    return rng.multinomial(n_items, np.full(n_items, 1 / n_items), size=reps) / n_items


def ci(samples: np.ndarray, level: float = 0.95) -> tuple[np.ndarray, np.ndarray]:
    """Central percentile interval of bootstrap samples along the first axis.

    Returns:
        The lower and upper bounds, each with the shape of one bootstrap sample.
    """
    alpha = (1 - level) / 2
    lo, hi = np.quantile(samples, [alpha, 1 - alpha], axis=0)
    return lo, hi


def wald(estimate: np.ndarray, boot: np.ndarray, contrast: np.ndarray | None = None) -> dict:
    """Wald test of ``contrast @ estimate == 0`` with the bootstrap covariance.

    Args:
        estimate: Point estimates, shape ``(k,)``.
        boot: Bootstrap samples of the same quantities, shape ``(reps, k)``.
        contrast: Contrast matrix with ``k`` columns; the identity when omitted.

    Returns:
        The statistic, its degrees of freedom and the chi-square p-value.

    Raises:
        ValueError: If the covariance of the contrasts is singular.
    """
    c = np.eye(len(estimate)) if contrast is None else contrast
    v = c @ estimate
    cov = c @ np.cov(boot, rowvar=False) @ c.T
    df = c.shape[0]
    if np.linalg.matrix_rank(cov) < df:
        raise ValueError(
            f"bootstrap covariance has rank {np.linalg.matrix_rank(cov)} < {df}: "
            "too few bootstrap repetitions or degenerate contrasts"
        )
    statistic = float(v @ np.linalg.solve(cov, v))
    return {"statistic": statistic, "df": df, "p": float(stats.chi2.sf(statistic, df))}


def equality_contrast(k: int) -> np.ndarray:
    """Rows ``e_j - e_k`` for j < k: all k estimates equal."""
    return np.hstack([np.eye(k - 1), -np.ones((k - 1, 1))])


def fixed_effect(gaps: np.ndarray, ses: np.ndarray) -> dict:
    """Inverse-variance pooling, Cochran's Q and I², the method of the submitted abstract.

    Kept only to reconcile the abstract: it treats the models as independent studies,
    which they are not (they answer the same items).
    """
    w = 1 / np.square(ses)
    pooled = float(np.sum(w * gaps) / np.sum(w))
    se = float(np.sqrt(1 / np.sum(w)))
    q = float(np.sum(w * np.square(gaps - pooled)))
    df = len(gaps) - 1
    return {
        "pooled": pooled,
        "ci_low": pooled - 1.96 * se,
        "ci_high": pooled + 1.96 * se,
        "Q": q,
        "df": df,
        "p": float(stats.chi2.sf(q, df)),
        "I2": max(0.0, (q - df) / q) * 100 if q else 0.0,
    }
