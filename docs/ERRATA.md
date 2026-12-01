# Correzioni all'abstract

Rispetto all'[abstract inviato](abstract_inviato.md) il 31 luglio 2026. [English](ERRATA.en.md).
Variazioni in francese, ricampionamento congiunto e test di Wald sono stati aggiunti dopo.

## Numeri

| | Abstract | Ora |
|---|---|---|
| Variazione, Llama 3.3 70B in italiano | 41,0 [32,3; 49,8] | 41,0 [32,2; 49,6], con 1.000.000 di ricampionamenti |
| Divario italiano − tedesco, istruzioni in inglese | stima combinata −3,3 [−5,6; −0,9] | media dei cinque modelli −3,9 [−7,2; −0,8] |
| Eterogeneità, istruzioni in inglese | Q 5,9; p 0,20; I² 33% | Wald χ²(4) = 6,8; p 0,15. Non rileva differenze, ma non dimostra che i divari siano uguali |
| Eterogeneità, due condizioni insieme | Q 64,6; I² 93,8% | non usata |
| Dataset B, stima combinata | −1,8 [−3,4; −0,1]; I² 17% | ritirata: solo descrittivo, da −5,9 a +2,9 |
| Quesiti per una semiampiezza di 5 punti | circa 125 | ritirato. Qui servirebbero da 86 a 311 quesiti; un compito nuovo va stimato a parte |

La stima combinata trattava i cinque modelli come studi indipendenti, ma rispondono agli stessi
quesiti. Rifatta con errori standard analitici dà Q 63,9, −3,2, p 0,21 e I² 32,0%
(`results/tables/withdrawn/legacy_fixed_effect.csv`). I valori dell'abstract sono compatibili con
errori standard bootstrap, ma il calcolo originale non è stato recuperato.

## Affermazioni corrette o ritirate

| Abstract | Perché | Ora |
|---|---|---|
| «Il dato nuovo è la sua interazione con il modello, non stimata nell'analisi originale» | La Figura 3 di Strasser et al. mostra già il fenomeno | Qui se ne stimano entità e intervallo |
| «L'interazione è concentrata in un modello» | Valeva per l'italiano | In italiano resta Llama 3.3 (+41,0). In francese c'è un secondo caso, Llama 3.1 (+25,4 [18,8; 32,1]) |
| «La penalità italiana quasi scompare» | Con istruzioni in inglese la media resta −3,9; Llama 3.3 −7,8 [−15,1; −0,7] | Un divario resta |
| Il divario con istruzioni in inglese è «small and homogeneous» | Un test non significativo non dimostra omogeneità | Ritirata |
| «Il crollo osservato è confinato al sottoinsieme valutato per confronto esatto» | Negli 8 quesiti a risposta multipla lo 0,0 viene da due quesiti opposti (+100 e −100) e sei zeri; togliendone uno si ha −14,3 o +14,3 | Ritirato |
| «Il pattern suggerisce che una parte sostanziale di quel divario rifletta l'aderenza al formato»; «il meccanismo è dimostrato per via indiretta» | Le risposte dei modelli non sono pubbliche, e lingua e formulazione del prompt cambiano insieme | Meccanismo non identificato |
| 21,4% «prossimo al caso» | Con la correzione a corrispondenza esatta può essere una coincidenza | Solo il valore |
| «Due corpora indipendenti e 16 valutazioni concordano su 2–3 punti» | Il Dataset B è aggregato e usa due esempi e un'altra lingua di riferimento | Ritirata |
| «Nella stessa condizione i corpora coincidono: ampiezza 9,1 punti nel primo, 8,8 nel secondo» | L'ampiezza dipende dal numero di modelli (5 e 11) | Ritirata |
| Il baseline di GPT-4o è «validato sugli altri dieci» | Troppo forte: la Tabella 4 riproduce 19 dei 20 valori italiani e spagnoli della C.9 (Qwen3 1.7B in spagnolo: 36,9 contro 37,0), e in inglese Gemma 3 4B dà 40,7 contro 50,7 | GPT-4o (89,6 e 87,5; +2,1) non è verificabile direttamente. Senza, gli estremi non cambiano |

Per Llama 3.1 8B e Qwen3 8B le Tabelle C.9 e C.10 di Ferrazzi et al. differiscono di pochi decimi
(49,2 e 48,9; 64,8 e 64,9). Qui si usa la C.9.

## Confermato

34.200 somministrazioni, 11.400 per lingua. OR pubblicati 0,64 (italiano), 0,92 (francese), 1,81
(istruzioni in inglese). Divario medio sulle due condizioni −8,5, e −3,6 senza Llama 3.3.

## Bibliografia

- Rif. 4 (Thellmann et al.): ACL 2026 Long Papers, pp. 41311–41334.
- Rif. 5 (Grzybowski et al.): pubblicato in *Findings of EMNLP 2025*.
