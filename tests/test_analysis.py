"""Point estimates are deterministic and pinned; bootstrap outputs get sanity checks."""

import numpy as np
import pandas as pd
import pytest

from siiam import stats
from siiam.analysis import run
from siiam.data import MODEL_LABELS, ROOT, load_dataset_a, load_dataset_b


@pytest.fixture(scope="module")
def data():
    return load_dataset_a()


@pytest.fixture(scope="module")
def results(data):
    return run(data, reps=500, hier_reps=100, seed=1)


def row(table, **kw):
    mask = np.logical_and.reduce([table[k] == v for k, v in kw.items()])
    assert mask.sum() == 1
    return table[mask].iloc[0]


def test_dataset_shape(data):
    assert data.cube.shape == (114, 5, 3, 2)
    assert data.runs.shape == (114, 5, 3, 2, 10)
    assert data.multiple_response.sum() == 8
    np.testing.assert_allclose(data.runs.mean(axis=-1), data.cube)


def test_cell_accuracy_matches_raw_frame(data, results):
    df = data.frame
    raw = df[(df.Model == "llama33-70b") & (~df.EngPrompt)]["IT_correct"].mean() * 100
    cell = row(
        results.tables["cell_accuracy"], model="Llama 3.3 70B", language="IT", condition="local"
    )
    assert cell["estimate"] == pytest.approx(raw)
    assert cell["estimate"] == pytest.approx(21.4035, abs=1e-4)


@pytest.mark.parametrize(
    ("model", "lang", "expected", "d_lang", "d_de"),
    [
        ("Llama 3.3 70B", "IT", 40.9649, 48.6842, 7.7193),
        ("Llama 3.1 405B", "FR", 25.4386, 37.3684, 11.9298),
    ],
)
def test_interaction_and_decomposition(results, model, lang, expected, d_lang, d_de):
    r = row(results.tables["interactions"], model=model, language=lang)
    assert r["estimate"] == pytest.approx(expected, abs=1e-4)
    assert r["delta_language"] - r["delta_german"] == pytest.approx(r["estimate"])
    assert r["delta_language"] == pytest.approx(d_lang, abs=1e-4)
    assert r["delta_german"] == pytest.approx(d_de, abs=1e-4)
    assert r["ci_low"] < r["estimate"] < r["ci_high"]


def test_submitted_abstract_numbers(results):
    legacy = results.tables["legacy_fixed_effect"].set_index("condition")
    assert legacy.loc["both conditions", "equal_weight_mean"] == pytest.approx(-8.5263, abs=1e-4)
    assert legacy.loc["both conditions", "Q"] == pytest.approx(63.914, abs=1e-3)
    assert legacy.loc["english", "pooled"] == pytest.approx(-3.2428, abs=1e-4)
    assert legacy.loc["english", "I2"] == pytest.approx(32.03, abs=1e-2)
    assert legacy.loc["local", "I2"] == pytest.approx(96.70, abs=1e-2)
    means = results.tables["model_means"]
    no33 = row(means, subset="excluding Llama 3.3 70B", quantity="IT-DE gap, both conditions")
    assert no33["estimate"] == pytest.approx(-3.5855, abs=1e-4)


def test_answer_type_split(results):
    r = row(results.tables["answer_type"], model="Llama 3.3 70B", language="IT")
    assert r["single_estimate"] == pytest.approx(-52.4528, abs=1e-4)
    assert r["multiple_estimate"] == pytest.approx(0.0, abs=1e-9)
    assert r["multiple_leave_one_out_min"] == pytest.approx(-14.2857, abs=1e-4)
    assert r["multiple_leave_one_out_max"] == pytest.approx(14.2857, abs=1e-4)
    assert r["single_interaction_estimate"] == pytest.approx(44.4340, abs=1e-4)
    assert r["multiple_interaction_estimate"] == pytest.approx(-5.0, abs=1e-9)


def test_language_contrast(results):
    t = results.tables["language_contrast"]
    assert row(t, model="Llama 3.3 70B")["estimate"] == pytest.approx(40.7018, abs=1e-4)
    assert row(t, model="Llama 3.1 405B")["estimate"] == pytest.approx(-19.6491, abs=1e-4)


def test_validation_rejects_non_binary(tmp_path, data):
    bad = data.frame.astype({"IT_correct": int})
    bad.loc[0, "IT_correct"] = 2
    path = tmp_path / "bad.csv"
    bad.to_csv(path, index=False)
    with pytest.raises(ValueError, match="binary"):
        load_dataset_a(path)


def test_wald_rejects_singular_covariance():
    boot = np.zeros((100, 2))
    with pytest.raises(ValueError, match="rank"):
        stats.wald(np.array([1.0, 2.0]), boot)


def test_dataset_b_matches_source_rows():
    b = load_dataset_b().set_index("model")
    # IT, ES: baseline rows of Table C.9, MedExpQA columns
    source = {
        "Llama 3.2 1B": (23.7, 27.3),
        "Qwen3 1.7B": (37.0, 37.0),
        "Gemma 3 4B": (49.7, 55.6),
        "MedGemma 4B": (56.5, 53.6),
        "Llama 3.1 8B": (49.2, 47.9),
        "Qwen3 8B": (60.1, 64.8),
        "Gemma 3 27B": (81.9, 82.2),
        "MedGemma 27B": (80.2, 84.6),
        "Qwen3 32B": (77.4, 81.1),
        "Llama 3.3 70B": (74.0, 77.0),
        # Table 4: value with traces minus its delta
        "GPT-4o": (87.0 - (-2.6), 89.9 - 2.4),
    }
    assert set(b.index) == set(source)
    for model, (italian, spanish) in source.items():
        assert b.loc[model, "it_accuracy"] == pytest.approx(italian)
        assert b.loc[model, "es_accuracy"] == pytest.approx(spanish)
        assert b.loc[model, "gap_it_minus_es"] == pytest.approx(italian - spanish)
    gaps, rest = b["gap_it_minus_es"], b["gap_it_minus_es"].drop("GPT-4o")
    assert (gaps.min(), gaps.max()) == (rest.min(), rest.max()) == (-5.9, 2.9)


def test_wald_uses_covariance():
    # columns with variance 2 and covariance 1, exactly
    z = np.array([[1, 1], [1, -1], [-1, 1], [-1, -1]]) * np.sqrt(3) / 2
    boot = z @ np.linalg.cholesky([[2.0, 1.0], [1.0, 2.0]]).T
    np.testing.assert_allclose(np.cov(boot, rowvar=False), [[2, 1], [1, 2]], atol=1e-12)
    # by hand: (1, 1) inv(S) (1, 1)' = 2/3, and 1 / var(x - y) = 1/2
    assert stats.wald(np.array([1.0, 1.0]), boot)["statistic"] == pytest.approx(2 / 3)
    eq = stats.wald(np.array([1.0, 0.0]), boot, stats.equality_contrast(2))
    assert eq["statistic"] == pytest.approx(1 / 2)
    assert eq["p"] == pytest.approx(0.4795001221869535)  # chi-square tail, 1 df


def test_ci_is_central_95():
    np.testing.assert_allclose(stats.ci(np.arange(101)), [2.5, 97.5])


def test_all_cells_match_groupby(data, results):
    n = 0
    for (model, eng), g in data.frame.groupby(["Model", "EngPrompt"]):
        for lang in ("DE", "FR", "IT"):
            cell = row(
                results.tables["cell_accuracy"],
                model=MODEL_LABELS[model],
                language=lang,
                condition="english" if eng else "local",
            )
            assert cell["estimate"] == pytest.approx(g[f"{lang}_correct"].mean() * 100)
            n += 1
    assert n == 30


def test_released_tables_match_code(results):
    tables = ROOT / "results" / "tables"
    for name in ("cell_accuracy", "gaps", "interactions", "model_means", "language_contrast"):
        released = pd.read_csv(tables / f"{name}.csv")["estimate"]
        np.testing.assert_allclose(released, results.tables[name]["estimate"], atol=1e-4)
    assert pd.read_csv(tables / "tests.csv")["p"].between(0, 1, inclusive="neither").all()


def test_wald_matches_chi2_under_independence():
    rng = np.random.default_rng(0)
    boot = rng.normal(size=(200_000, 3))
    out = stats.wald(np.array([1.0, 0.0, 0.0]), boot)
    assert out["df"] == 3
    assert out["statistic"] == pytest.approx(1.0, rel=0.02)
    eq = stats.wald(np.array([1.0, 1.0, 1.0]), boot, stats.equality_contrast(3))
    assert eq["statistic"] == pytest.approx(0.0, abs=1e-9)
