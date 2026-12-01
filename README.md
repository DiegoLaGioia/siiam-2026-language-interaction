# Lingua delle istruzioni e divario dell'italiano nei quesiti medici

[Poster (PDF)](poster/poster_SIIAM_2026.pdf) · [Correzioni all'abstract](docs/ERRATA.md) ·
[English](#english)

Poster al 4° Annual Meeting SIIAM, Genova, 11–12 dicembre 2026. Diego La Gioia, Università di Pisa.

![Variazione del divario rispetto al tedesco](results/figures/change_it.png)

Cinque modelli rispondono agli stessi 114 quesiti svizzeri in tedesco, francese e italiano, con
istruzioni nella lingua del quesito oppure in inglese
([Strasser et al. 2026](https://doi.org/10.2196/81399)). Passando all'inglese, i due svantaggi
più ampi rispetto al tedesco sono quelli che si riducono di più.

| Divario rispetto al tedesco | Istruzioni nella lingua del quesito | In inglese | Variazione (IC 95%) |
|---|---|---|---|
| Llama 3.3 70B, italiano | −48,8 | −7,8 | **+41,0** (32,2–49,6) |
| Llama 3.1 405B, francese | −28,0 | −2,5 | **+25,4** (18,8–32,1) |
| Altre otto combinazioni | | | da −5,4 a +5,8 |

Punti percentuali. Le variazioni differiscono fra modelli (Wald χ²(4) = 99 in italiano, 60 in
francese, p < 0,001). Con istruzioni in inglese l'italiano resta in media 3,9 punti sotto il
tedesco (0,8–7,2).

La Figura 3 di Strasser et al. mostra già il calo dei Llama con istruzioni nella lingua del quesito.
Qui ne stimo l'entità, quesito per quesito, con il suo intervallo.

**Limiti.** Un benchmark, cinque modelli, una formulazione del prompt per lingua. Le risposte dei
modelli non sono pubbliche, quindi il meccanismo resta ignoto. Il secondo dataset (MedExpQA,
[Ferrazzi et al.](https://arxiv.org/abs/2512.05658v2)) ha sempre istruzioni in inglese ed è solo
descrittivo.

## Riprodurre

```bash
uv sync --locked
uv run siiam     # rigenera results/ in 1-2 minuti
uv run pytest
```

Serve [uv](https://docs.astral.sh/uv/). Le analisi ritirate dopo l'abstract sono in
`results/tables/withdrawn/`. Per rigenerare il poster serve il template del congresso, che non è
incluso: `uv run --group poster python poster/build_poster.py TEMPLATE.pptx OUT.pptx`.

## English

Poster for the SIIAM 2026 meeting (Genoa, 11–12 December 2026), in Italian.
[Corrections to the abstract](docs/ERRATA.en.md).

![Change in the gap versus German](results/figures/change_en.png)

Five models answered the same 114 Swiss medical questions in German, French and Italian, with
instructions in the question language or in English
([Strasser et al. 2026](https://doi.org/10.2196/81399)). With English instructions, the Italian
gap versus German in Llama 3.3 70B went from −48.8 to −7.8 points (change +41.0, 95% CI 32.2 to
49.6), and the French gap in Llama 3.1 405B from −28.0 to −2.5 (+25.4, 18.8 to 32.1). The other
eight changes range from −5.4 to +5.8, and the changes differ across models (Wald χ²(4) = 99 for
Italian, 60 for French, p < 0.001).

The question is the unit, and one bootstrap resamples the same questions for every model and
condition. Intervals are not adjusted for multiple comparisons. Figure 3 of the original paper
already shows the pattern; this work measures it. One benchmark, five models, one prompt wording
per language; model answers are not public, so the mechanism is unknown. The second dataset
(MedExpQA, [Ferrazzi et al.](https://arxiv.org/abs/2512.05658v2)) is descriptive only.

## Licenze

Codice MIT, testi e figure CC BY 4.0 ([LICENSE](LICENSE)). I dati di terzi mantengono le loro
licenze ([THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)). Per citare: [CITATION.cff](CITATION.cff).
