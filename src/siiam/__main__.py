"""Regenerate every table, figure and summary: ``uv run siiam``."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .analysis import SEED, run
from .data import ROOT, load_dataset_a
from .figures import draw_all

# Analyses of the submitted abstract that were withdrawn or replaced (docs/ERRATA.md)
WITHDRAWN = {"answer_type", "multiple_response_items", "legacy_fixed_effect", "sample_size"}


def main(argv: list[str] | None = None) -> None:
    """Run the analysis and write tables, ``summary.json`` and figures under ``--out``.

    Analyses of the abstract later withdrawn or replaced go to ``tables/withdrawn``.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "results")
    parser.add_argument("--reps", type=int, default=1_000_000, help="item bootstrap repetitions")
    parser.add_argument(
        "--hier-reps", type=int, default=10_000, help="hierarchical bootstrap repetitions"
    )
    parser.add_argument("--seed", type=int, default=SEED)
    parser.add_argument("--no-figures", action="store_true")
    args = parser.parse_args(argv)
    if args.reps < 1000 or args.hier_reps < 1000:
        parser.error("use at least 1000 repetitions for percentile intervals")

    res = run(load_dataset_a(), reps=args.reps, hier_reps=args.hier_reps, seed=args.seed)
    tables = args.out / "tables"
    (tables / "withdrawn").mkdir(parents=True, exist_ok=True)
    for name, table in res.tables.items():
        if "p" in table:  # keep small p-values readable instead of rounding them to 0.0000
            table = table.assign(p=table["p"].map(lambda v: f"{v:.3g}"))
        folder = tables / "withdrawn" if name in WITHDRAWN else tables
        path = folder / f"{name}.csv"
        table.to_csv(path, index=False, float_format="%.4f", lineterminator="\n")
    summary = json.dumps(res.summary, indent=2, ensure_ascii=False, default=float)
    (args.out / "summary.json").write_text(summary + "\n", encoding="utf-8", newline="\n")
    if not args.no_figures:
        for lang in ("it", "en"):
            draw_all(res.tables, args.out / "figures", lang)
    print(summary)


if __name__ == "__main__":
    main()
