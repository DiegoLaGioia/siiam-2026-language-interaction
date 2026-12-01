# Corrections to the abstract

Relative to the [abstract submitted](abstract_inviato.md) on 31 July 2026 (in Italian).
[Italiano](ERRATA.md). French changes, joint resampling and Wald tests were added afterwards.

## Numbers

| | Abstract | Now |
|---|---|---|
| Change, Llama 3.3 70B in Italian | 41.0 [32.3, 49.8] | 41.0 [32.2, 49.6], with 1,000,000 resamples |
| Italian − German gap, English instructions | pooled −3.3 [−5.6, −0.9] | mean of five models −3.9 [−7.2, −0.8] |
| Heterogeneity, English instructions | Q 5.9, p 0.20, I² 33% | Wald χ²(4) = 6.8, p 0.15. No difference detected, which does not make the gaps equal |
| Heterogeneity, both conditions | Q 64.6, I² 93.8% | not used |
| Dataset B, pooled | −1.8 [−3.4, −0.1], I² 17% | withdrawn: descriptive only, −5.9 to +2.9 |
| Items for a five-point half-width | about 125 | withdrawn. Here 86 to 311 items; a new task needs its own estimate |

Pooling treated the five models as independent studies, but they answer the same questions.
Redone with analytic standard errors it gives Q 63.9, −3.2, p 0.21 and I² 32.0%
(`results/tables/withdrawn/legacy_fixed_effect.csv`). The abstract's values fit bootstrap standard
errors, but the original calculation was not recovered.

## Claims corrected or withdrawn

| Abstract | Why | Now |
|---|---|---|
| The interaction with the model is new and was not estimated in the original analysis | Figure 3 of Strasser et al. already shows it | This work measures its size and interval |
| The interaction is concentrated in one model | True for Italian | Italian: still Llama 3.3 (+41.0). French adds a second case, Llama 3.1 (+25.4 [18.8, 32.1]) |
| The Italian penalty almost disappears | With English instructions the mean is still −3.9; Llama 3.3 −7.8 [−15.1, −0.7] | A gap remains |
| With English instructions the gap is "small and homogeneous" | A non-significant test does not show homogeneity | Withdrawn |
| The drop is confined to the items scored by exact match | In the 8 multiple-answer items the 0.0 comes from two opposite items (+100, −100) and six zeros; dropping one gives −14.3 or +14.3 | Withdrawn |
| Format adherence may explain much of the gap; the mechanism "is shown indirectly" | Model answers are not public, and language and prompt wording change together | Mechanism not identified |
| 21.4% "close to chance" | With exact-match scoring this may be a coincidence | The value only |
| Two corpora and 16 evaluations agree on a gap of 2–3 points | Dataset B is aggregate, uses two examples and another reference language | Withdrawn |
| Under the same condition the range is 9.1 points in one corpus and 8.8 in the other | The range depends on the number of models (5 and 11) | Withdrawn |
| The GPT-4o baseline was "validated on the other ten" | Too strong: Table 4 reproduces 19 of the 20 Italian and Spanish values in C.9 (Qwen3 1.7B Spanish: 36.9 vs 37.0), and in English Gemma 3 4B gives 40.7 vs 50.7 | GPT-4o (89.6 and 87.5; +2.1) cannot be checked directly. Without it the range is unchanged |

For Llama 3.1 8B and Qwen3 8B, Tables C.9 and C.10 of Ferrazzi et al. differ by a few tenths
(49.2 and 48.9; 64.8 and 64.9). C.9 is used here.

## Confirmed

34,200 model calls, 11,400 per language. Published OR 0.64 (Italian), 0.92 (French), 1.81 (English
instructions). Mean gap over both conditions −8.5, and −3.6 without Llama 3.3.

## References

- Ref. 4 (Thellmann et al.): ACL 2026 Long Papers, pp. 41311–41334.
- Ref. 5 (Grzybowski et al.): published in *Findings of EMNLP 2025*.
