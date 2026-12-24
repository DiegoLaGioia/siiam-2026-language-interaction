"""Load and validate the primary sources.

Dataset A is sheet "All Results" of Multimedia Appendix 1 of Strasser et al.
(JMIR Med Educ 2026;12:e81399), see data/README.md.
Dataset B is a set of rounded aggregate accuracies read from Ferrazzi et al.
(arXiv:2512.05658v2, Tables 4 and C.9) and is only ever used descriptively.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RAW_A = ROOT / "data" / "strasser_item_scores.csv"

MODELS = ("claude-sonnet-3.7", "deepseek-v3", "gpt4o", "llama31-405b", "llama33-70b")
MODEL_LABELS = {
    "claude-sonnet-3.7": "Claude Sonnet 3.7",
    "deepseek-v3": "DeepSeek V3",
    "gpt4o": "GPT-4o",
    "llama31-405b": "Llama 3.1 405B",
    "llama33-70b": "Llama 3.3 70B",
}
LANGS = ("DE", "FR", "IT")
CONDITIONS = ("local", "english")  # EngPrompt False / True
N_ITEMS, N_RUNS = 114, 10


@dataclass(frozen=True)
class DatasetA:
    """Dataset A in the two shapes the analysis needs.

    ``cube[i, m, l, c]`` is the accuracy of item ``i`` averaged over the 10 runs, for
    model ``m``, question language ``l`` and instruction condition ``c``; the item is
    the inferential unit. ``runs[i, m, l, c, r]`` keeps the binary outcome of each run
    for the hierarchical bootstrap.
    """

    frame: pd.DataFrame
    item_ids: np.ndarray
    multiple_response: np.ndarray  # bool per item: AnswerType == 1
    cube: np.ndarray
    runs: np.ndarray


def load_dataset_a(path: Path = RAW_A) -> DatasetA:
    """Read Dataset A, check its structure and arrange it as item-level arrays.

    Args:
        path: Item-level scores, one row per item, model, run and instruction condition.

    Returns:
        The validated dataset, with items in the order of their sorted ``Unique ID``.

    Raises:
        ValueError: If any structural check fails; the message lists all the failed ones.
    """
    df = pd.read_csv(path)
    required = {
        "Unique ID",
        "Question Set",
        "EngPrompt",
        "Model",
        "Run",
        "DE_correct",
        "FR_correct",
        "IT_correct",
        "AnswerType",
        "Category",
        "Acute",
        "Diagnosis",
    }
    outcome_cols = [f"{lang}_correct" for lang in LANGS]
    answer_type = df.groupby("Unique ID")["AnswerType"].agg(["first", "nunique"])
    checks = {
        f"columns differ from expected: {set(df.columns) ^ required}": set(df.columns) == required,
        "unexpected number of rows": len(df) == N_ITEMS * len(MODELS) * N_RUNS * len(CONDITIONS),
        "unexpected number of items": df["Unique ID"].nunique() == N_ITEMS,
        "unexpected models": set(df["Model"]) == set(MODELS),
        "unexpected run indices": set(df["Run"]) == set(range(N_RUNS)),
        "EngPrompt must be boolean": set(df["EngPrompt"]) == {False, True},
        "missing values": not df.isna().any().any(),
        "duplicated item-model-run-condition rows": not df.duplicated(
            ["Unique ID", "Model", "Run", "EngPrompt"]
        ).any(),
        "outcomes must be binary": df[outcome_cols].isin([0, 1, True, False]).all().all(),
        "AnswerType must be 0 or 1": df["AnswerType"].isin([0, 1]).all(),
        "AnswerType must be constant within item": answer_type["nunique"].eq(1).all(),
        "expected 106 single- and 8 multiple-response items": answer_type["first"].eq(1).sum() == 8,
    }
    failed = [message for message, ok in checks.items() if not ok]
    if failed:
        raise ValueError(f"{path.name} failed validation: " + "; ".join(failed))

    item_ids = answer_type.index.to_numpy()
    multiple = answer_type["first"].eq(1).to_numpy()

    ordered = df.assign(
        _item=pd.Categorical(df["Unique ID"], categories=item_ids),
        _model=pd.Categorical(df["Model"], categories=MODELS),
        _cond=df["EngPrompt"].map({False: 0, True: 1}),
    ).sort_values(["_item", "_model", "_cond", "Run"])
    outcomes = ordered[outcome_cols].to_numpy(float)
    # rows are item × model × condition × run; columns are languages
    runs = outcomes.reshape(N_ITEMS, len(MODELS), len(CONDITIONS), N_RUNS, len(LANGS))
    runs = runs.transpose(0, 1, 4, 2, 3)  # -> item, model, lang, condition, run
    return DatasetA(
        frame=df,
        item_ids=item_ids,
        multiple_response=multiple,
        cube=runs.mean(axis=-1),
        runs=runs,
    )


# MedExpQA baselines (2-shot, English instructions) from Ferrazzi et al. Table C.9;
# GPT-4o is not in C.9 and is reconstructed as the Table 4 value minus its published delta.
DATASET_B = (
    ("Llama 3.2 1B", 23.7, 27.3, "Table C.9"),
    ("Qwen3 1.7B", 37.0, 37.0, "Table C.9"),
    ("Gemma 3 4B", 49.7, 55.6, "Table C.9"),
    ("MedGemma 4B", 56.5, 53.6, "Table C.9"),
    ("Llama 3.1 8B", 49.2, 47.9, "Table C.9"),
    ("Qwen3 8B", 60.1, 64.8, "Table C.9"),
    ("Gemma 3 27B", 81.9, 82.2, "Table C.9"),
    ("MedGemma 27B", 80.2, 84.6, "Table C.9"),
    ("Qwen3 32B", 77.4, 81.1, "Table C.9"),
    ("Llama 3.3 70B", 74.0, 77.0, "Table C.9"),
    ("GPT-4o", 89.6, 87.5, "Table 4 minus published delta"),
)


def load_dataset_b() -> pd.DataFrame:
    """Return the MedExpQA accuracies with the Italian minus Spanish gap, in percentage points.

    Descriptive only: these are rounded aggregates over 622 items, without item-level scores.
    """
    out = pd.DataFrame(DATASET_B, columns=["model", "it_accuracy", "es_accuracy", "source"])
    out["gap_it_minus_es"] = (out["it_accuracy"] - out["es_accuracy"]).round(1)
    out["n_items"] = 622
    return out
