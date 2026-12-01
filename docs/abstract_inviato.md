# Abstract inviato a SIIAM (31 luglio 2026)

Testo inviato, senza modifiche. Alcune affermazioni sono state poi corrette o ritirate:
vedi [ERRATA.md](ERRATA.md) ([English](ERRATA.en.md)).

---

## CAMPO 1 - TITOLO

L'interazione fra modello e lingua delle istruzioni può dominare la penalità dell'italiano nei benchmark medici multilingue: analisi secondaria di due dataset a item paralleli

---

## CAMPO 2 - SHORT SUMMARY

Published benchmarks report lower medical question-answering accuracy in Italian. We re-analysed two public parallel-item datasets (114 and 622 items; 16 evaluations of 14 distinct models). With instructions in English, the Italian gap was small and homogeneous: pooled -3.3 and -1.8 points, I-squared 33 and 17 percent. With instructions in the question language, one model shifted 41.0 points and heterogeneity reached 96.7 percent. Excluding it, the aggregate penalty falls to -3.6.

---

## CAMPO 3 - TESTO

Introduzione

Le strutture sanitarie valutano l'adozione di modelli linguistici sull'evidenza pubblicata. Nello studio svizzero qui rianalizzato l'italiano risulta svantaggiato rispetto al tedesco (odds ratio 0,64), mentre il francese non differisce. Lo stesso studio riporta che le istruzioni in inglese danno prestazioni migliori di quelle nella lingua del quesito (odds ratio 1,81). I due effetti sono però stimati in modelli separati, per vincoli di convergenza, e l'interazione non è quantificata. Resta aperto se la penalità sia della lingua o della configurazione.

Metodi

Analisi secondaria di due dataset pubblici a item paralleli. Il primo comprende 114 quesiti a scelta multipla tradotti da traduttori medici professionali in tedesco, francese e italiano, da una piattaforma svizzera di autovalutazione comparabile per difficoltà all'esame federale, con esiti di correttezza per 5 modelli, 10 ripetizioni e 2 condizioni di istruzioni, nella lingua del quesito oppure in inglese (11.400 somministrazioni per lingua, 34.200 in totale). Il secondo comprende 622 casi clinici dagli esami MIR spagnoli, tradotti automaticamente e revisionati manualmente in italiano, con accuratezze per 11 modelli e istruzioni in inglese; usati i baseline dell'appendice, senza tracce di ragionamento. Il baseline dell'unico modello proprietario è stato ricostruito dai delta pubblicati e validato sugli altri dieci. Il divario è la differenza fra accuratezza in ciascuna lingua e nella lingua di riferimento, stimata nel primo dataset come media delle differenze appaiate per item con bootstrap; l'eterogeneità con la Q di Cochran e l'indice I quadrato. Nel secondo, note le sole accuratezze aggregate, gli intervalli sono conservativi.

Risultati

Aggregando le due condizioni il divario va da +3,2 a -28,3 punti percentuali, media -8,5, con eterogeneità quasi totale (Q 64,6 con 4 gradi di libertà; I quadrato 93,8 per cento). Separando le condizioni, con istruzioni in inglese il divario va da +1,3 a -7,8, la stima combinata è -3,3 (IC al 95 per cento da -5,6 a -0,9) e l'eterogeneità non è significativa (Q 5,9; p 0,20; I quadrato 33 per cento). Nella lingua del quesito il divario va da +5,2 a -48,8 e l'eterogeneità sale al 96,7 per cento.

L'interazione è concentrata in un modello e non è un effetto generale. Llama 3.3 70B varia di 41,0 punti fra le condizioni (IC da 32,3 a 49,8) e in italiano scende a 21,4 per cento, prossimo al caso. Il codice di valutazione originale assegna la correttezza per confronto esatto di stringa sui 106 item a risposta singola e ripulisce la risposta sugli 8 a risposta multipla. Il crollo osservato è confinato al sottoinsieme valutato per confronto esatto: -52,5 punti contro 0,0, differenza 52,5 (IC da 15,7 a 88,3). Escluso quel modello la media aggregata passa da -8,5 a -3,6. Il pattern suggerisce che una parte sostanziale di quel divario rifletta l'aderenza al formato più che la sola conoscenza medica.

Il secondo dataset, con istruzioni inglesi, dà divari da +2,9 a -5,9, stima combinata -1,8 (IC da -3,4 a -0,1), I quadrato 17 per cento. Tre modelli hanno stima positiva, nessuno distinguibile da zero. Nella stessa condizione i corpora coincidono: ampiezza 9,1 punti nel primo, 8,8 nel secondo.

Discussione

L'effetto principale della lingua delle istruzioni è già noto. Il dato nuovo è la sua interazione con il modello, non stimata nell'analisi originale. Condizionando sulla configurazione la penalità italiana quasi scompare: due corpora indipendenti e 16 valutazioni concordano su 2-3 punti. La penalità aggregata di -8,5 nasce dal mediare su una condizione in cui un modello collassa.

Ne segue che una stima mediata su configurazioni diverse non serve a decidere un'adozione, e che prima di attribuire alla lingua un risultato scadente va verificato anche il parsing. Chi operi in italiano deve provare entrambe le configurazioni sui propri compiti: la differenza può valere decine di punti. Servono item paralleli, una terza lingua di controllo e circa 125 item per una semiampiezza di 5 punti.

Limiti: due soli corpora, 5 e 11 modelli, non un campione casuale; le risposte grezze non sono pubbliche, quindi il meccanismo è dimostrato per via indiretta; l'italiano è lingua di traduzione in entrambi i corpora, professionale nel primo e automatica con revisione nel secondo; il secondo dataset non fornisce esiti per item. Codice disponibile pubblicamente.

---

## CAMPO 4 - TABELLA

Divario di accuratezza in italiano rispetto alla lingua di riferimento del corpus (punti percentuali)

Dataset A (114 item, rif. tedesco) | istruzioni nella lingua del quesito | istruzioni in inglese
Claude Sonnet 3.7 | +5,2 | +1,3
DeepSeek V3 | -2,5 | -2,4
GPT-4o | -6,8 | -4,0
Llama 3.1 405B | -12,6 | -6,8
Llama 3.3 70B | -48,8 | -7,8

Dataset B (622 item, rif. spagnolo, istruzioni in inglese)
MedGemma 4B +2,9 | GPT-4o +2,1 | Llama 3.1 8B +1,3 | Qwen3 1.7B 0,0 | Gemma 3 27B -0,3 | Llama 3.3 70B -3,0 | Llama 3.2 1B -3,6 | Qwen3 32B -3,7 | MedGemma 27B -4,4 | Qwen3 8B -4,7 | Gemma 3 4B -5,9

---

## CAMPO 5 - BIBLIOGRAFIA

1. Strasser LM, Anschuetz W, Dennstädt F, Hastings J. Performance evaluation of large language models in multilingual medical multiple-choice questions: mixed methods study. JMIR Med Educ. 2026;12:e81399.
2. Alonso I, Oronoz M, Agerri R. MedExpQA: multilingual benchmarking of large language models for medical question answering. Artif Intell Med. 2024;155:102938.
3. Ferrazzi P, Soroa A, Agerri R. Multilingual medical reasoning for question answering with large language models. arXiv [preprint]. 2025 Dec (rev. 2026 Mar). arXiv:2512.05658v2.
4. Thellmann KD, Stadler B, Färber M, Lehmann J. Quantifying the impact of translation errors on multilingual LLM evaluation. In: Proceedings of the 64th Annual Meeting of the Association for Computational Linguistics (Volume 1: Long Papers). 2026.
5. Grzybowski Ł, Pokrywka J, Ciesiółka M, Kaczmarek JI, Kubis M. Polish-English medical knowledge transfer: a new benchmark and results. arXiv [preprint]. 2024 Dec. arXiv:2412.00559.
