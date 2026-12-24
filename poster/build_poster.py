"""Fill the official SIIAM 2026 template (70 x 100 cm) and check every printed estimate.

Usage: uv run --group poster python poster/build_poster.py TEMPLATE.pptx OUT.pptx
The template belongs to the meeting and is not redistributed here.
"""

import sys
import tempfile
from pathlib import Path

import pandas as pd
import qrcode
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Cm, Pt

TABLES = Path(__file__).resolve().parents[1] / "results" / "tables"
FIGURES = TABLES.parent / "figures"
URL = "https://github.com/DiegoLaGioia/siiam-2026-language-interaction"
KEEP = {91, 133, 134, 135, 136, 139, 140, 141}  # header, footer, logos, date
BLACK, WHITE, GREY = RGBColor(0, 0, 0), RGBColor(255, 255, 255), RGBColor(0xEC, 0xEC, 0xEC)


def check_numbers():
    """Check that the numbers printed on the poster match the result tables.

    Printed values are typed here by hand and compared at the precision shown on the poster.

    Raises:
        AssertionError: If a value, a count or the headline claim no longer holds.
    """
    inter = pd.read_csv(TABLES / "interactions.csv").set_index(["model", "language"])
    gaps = pd.read_csv(TABLES / "gaps.csv").set_index(["model", "language", "condition"])
    cells = pd.read_csv(TABLES / "cell_accuracy.csv").set_index(["model", "language", "condition"])
    tests = pd.read_csv(TABLES / "tests.csv").set_index(["language", "hypothesis"])
    means = pd.read_csv(TABLES / "model_means.csv").set_index(["subset", "quantity"])
    b = pd.read_csv(TABLES / "dataset_b.csv")
    a, f = ("Llama 3.3 70B", "IT"), ("Llama 3.1 405B", "FR")
    claude = ("Claude Sonnet 3.7", "FR")
    c = ["estimate", "ci_low", "ci_high"]
    full = c + ["delta_language", "delta_german"]
    rest = inter.drop([a, f])
    eq = [(lang, "interaction equal across models") for lang in ("IT", "FR")]
    printed = [
        (inter.loc[a, full], [41.0, 32.2, 49.6, 48.7, 7.7]),
        (inter.loc[f, full], [25.4, 18.8, 32.1, 37.4, 11.9]),
        ([rest.estimate.min(), rest.estimate.max()], [-5.4, 5.8]),
        (gaps.loc[a + ("local",), c[:1]], [-48.8]),
        (gaps.loc[a + ("english",), c], [-7.8, -15.1, -0.7]),
        (gaps.loc[f + ("local",), c[:1]], [-28.0]),
        (gaps.loc[f + ("english",), c[:1]], [-2.5]),
        (inter.loc[claude, c], [-5.4, -9.4, -1.3]),
        ([gaps.loc[claude + (x,), "estimate"] for x in ("local", "english")], [8.3, 2.9]),
        ([cells.loc[k + ("local",), "estimate"] for k in (a, f)], [21.4, 43.1]),
        (tests.loc[eq, "statistic"].round(0), [99, 60]),
        (means.loc[("all five models", "IT-DE gap, english"), c], [-3.9, -7.2, -0.8]),
        ([b.gap_it_minus_es.min(), b.gap_it_minus_es.max()], [-5.9, 2.9]),
    ]
    n = 0
    for got, want in printed:
        for g, w in zip(list(got), want, strict=True):
            assert f"{g:.1f}" == f"{w:.1f}", (g, w)
            n += 1
    assert len(rest) == 8 and len(b) == 11 and (b.n_items == 622).all()
    assert tests.loc[eq, "p"].between(0, 0.001, inclusive="neither").all()
    # headline: the two most negative gaps are also the two that narrowed most
    local = gaps.xs("local", level="condition").estimate
    english = gaps.xs("english", level="condition").estimate
    assert set(local.nsmallest(2).index) == {a, f}
    assert set((local.abs() - english.abs()).nlargest(2).index) == {a, f}
    print(n, "printed values match the tables")


def text(slide, x, y, w, h, paras, size, align=PP_ALIGN.LEFT, gap=8, name=None):
    """Add a text box to the slide, in black Arial.

    Args:
        slide: Slide to draw on.
        x: Left edge, in cm.
        y: Top edge, in cm.
        w: Width, in cm.
        h: Height, in cm.
        paras: Strings or lists of runs; a run is text or ``("b", text)`` for bold.
        size: Font size, in points.
        align: Paragraph alignment.
        gap: Space after each paragraph, in points.
        name: Optional shape name.
    """
    box = slide.shapes.add_textbox(Cm(x), Cm(y), Cm(w), Cm(h))
    if name:
        box.name = name
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment, p.space_after = align, Pt(gap)
        for run in [para] if isinstance(para, str) else para:
            kind, s = run if isinstance(run, tuple) else ("", run)
            r = p.add_run()
            r.text, r.font.size, r.font.name = s, Pt(size), "Arial"
            r.font.bold, r.font.color.rgb = kind == "b", BLACK


def section(slide, x, y, w, h, heading, grey):
    """Draw a poster panel: a bordered box (cm) with a black heading bar, grey or white inside."""
    body = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Cm(x), Cm(y), Cm(w), Cm(h))
    body.fill.solid()
    body.fill.fore_color.rgb = GREY if grey else WHITE
    body.line.color.rgb, body.line.width = BLACK, Pt(1.5)
    body.shadow.inherit = False
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Cm(x), Cm(y), Cm(w), Cm(1.9))
    bar.fill.solid()
    bar.fill.fore_color.rgb = BLACK
    bar.line.fill.background()
    bar.shadow.inherit = False
    bar.name = heading
    bar.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = bar.text_frame.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text, r.font.size, r.font.name, r.font.color.rgb = heading, Pt(38), "Arial", WHITE


def qr_image():
    """Write the QR code of the repository URL to a temporary PNG and return its path."""
    q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=40, border=4)
    q.add_data(URL)
    q.make(fit=True)
    path = Path(tempfile.mkdtemp()) / "qr.png"
    q.make_image().save(path)
    return str(path)


# the same values as they must read on the slide; text boxes are typed separately from the tables
ON_SLIDE = (
    "divario da −48,8 a −7,8; variazione +41,0 (IC 95% da 32,2 a 49,6)",
    "L’italiano sale di 48,7 punti, il tedesco di 7,7",
    "divario da −28,0 a −2,5; variazione +25,4 (da 18,8 a 32,1)",
    "Il francese sale di 37,4 punti, il tedesco di 11,9",
    "da −5,4 a +5,8 punti",
    "χ²(4) = 99 (italiano) e 60 (francese), entrambi p < 0,001",
    "divari fra italiano e spagnolo da −5,9 a +2,9 punti",
    "in media −3,9 punti (da −7,2 a −0,8); "
    "per Llama 3.3 è −7,8 (da −15,1 a −0,7)",
    "da +8,3 a +2,9 (variazione −5,4; da −9,4 a −1,3)",
)


def check_slide(slide):
    """Check that every sentence of ``ON_SLIDE`` appears on the finished slide.

    Whitespace is normalised first, because a sentence may be split across text runs.

    Raises:
        AssertionError: If a sentence is missing.
    """
    words = " ".join(
        r.text for sh in slide.shapes if sh.has_text_frame
        for para in sh.text_frame.paragraphs for r in para.runs
    )
    words = " ".join(words.split())
    missing = [t for t in ON_SLIDE if t not in words]
    assert not missing, f"not on the slide as checked: {missing}"
    print(len(ON_SLIDE), "sentences with printed values found on the slide")


def main(template, out):
    """Build the poster from the official template and save it.

    The printed numbers are checked before drawing and the sentences after, so a failed check
    leaves no output file.

    Args:
        template: Path of the official PowerPoint template.
        out: Path of the poster to write.
    """
    check_numbers()
    prs = Presentation(template)
    s = prs.slides[0]
    for sh in list(s.shapes):
        if sh.shape_id not in KEEP:
            sh._element.getparent().remove(sh._element)

    text(s, 2, 12.3, 66, 6, [[("b", "L’interazione fra modello e lingua delle istruzioni può "
         "dominare la penalità dell’italiano nei benchmark medici multilingue: analisi secondaria "
         "di due dataset a item paralleli")]], 50, PP_ALIGN.CENTER, 0, "Titolo")
    text(s, 2, 18.8, 66, 2.5, ["Diego La Gioia", "Studente, Corso di Laurea Magistrale in "
         "Medicina e Chirurgia, Università di Pisa"], 29, PP_ALIGN.CENTER, 0, "Autore")

    L, R, W, B = 2, 36, 32, 28
    section(s, L, 21.6, W, 9.6, "INTRODUZIONE", False)
    text(s, L + 0.8, 23.9, W - 1.6, 7, [
        "Su quesiti medici paralleli, Strasser et al. [1] trovano un’accuratezza più bassa in "
        "italiano che in tedesco (OR 0,64) e più alta con istruzioni in inglese (OR 1,81). La "
        "loro Fig. 3 mostra già che i Llama vanno male in francese e in italiano quando le "
        "istruzioni sono nella lingua del quesito."], B)
    section(s, L, 31.8, W, 7.1, "OBIETTIVI", True)
    text(s, L + 0.8, 34.1, W - 1.6, 4.6, [
        "Misurare, quesito per quesito, quanto cambia il divario rispetto al tedesco quando le "
        "istruzioni passano all’inglese, e se il cambiamento è diverso fra modelli."], B)
    section(s, R, 21.6, W, 17.3, "METODOLOGIA", True)
    text(s, R + 0.8, 23.8, W - 1.6, 15, [
        [("b", "Dataset A [1]: "), "114 quesiti svizzeri di esercitazione a scelta multipla, solo "
         "testo, in versioni professionali tedesca, francese e italiana; 5 modelli; 10 "
         "ripetizioni per quesito, lingua e istruzioni."],
        [("b", "Divario: "), "accuratezza nella lingua meno accuratezza in tedesco, sugli stessi "
         "quesiti."],
        [("b", "Variazione: "), "divario con istruzioni in inglese meno divario con istruzioni "
         "nella lingua del quesito. Anche il tedesco passa all’inglese."],
        [("b", "Inferenza: "), "l’unità è il quesito. Un solo bootstrap ricampiona gli stessi "
         "quesiti per tutti i modelli e le condizioni (1.000.000 di volte). IC 95% individuali; "
         "per ogni lingua, un test di Wald verifica se le cinque variazioni sono uguali."],
        [("b", "Dataset B [2]: "), "MedExpQA, 622 quesiti, 11 modelli; istruzioni sempre in "
         "inglese, due esempi con la sola risposta; solo punteggi aggregati."]], 26, gap=4)

    section(s, L, 39.6, 66, 34.8, "RISULTATI", False)
    text(s, L + 1, 41.9, 64, 3.4, [[("b", "Con istruzioni in inglese si riducono di più i due "
         "svantaggi più ampi rispetto al tedesco:")], [("b", "italiano di 41 punti "
         "percentuali (Llama 3.3), francese di 25 (Llama 3.1)")]], 36, PP_ALIGN.CENTER, 0)
    s.shapes.add_picture(str(FIGURES / "change_it.png"), Cm(L + 0.8), Cm(46.5), Cm(39), Cm(12.9))
    text(s, 43, 45.5, 24.2, 15.5, [
        [("b", "Llama 3.3 70B, italiano: "), "divario da −48,8 a −7,8; variazione +41,0 (IC 95% "
         "da 32,2 a 49,6). L’italiano sale di 48,7 punti, il tedesco di 7,7."],
        [("b", "Llama 3.1 405B, francese: "), "divario da −28,0 a −2,5; variazione +25,4 (da 18,8 "
         "a 32,1). Il francese sale di 37,4 punti, il tedesco di 11,9."],
        [("b", "Altre otto variazioni: "), "da −5,4 a +5,8 punti."],
        [("b", "Le variazioni differiscono fra modelli: "), "χ²(4) = 99 (italiano) e 60 "
         "(francese), entrambi p < 0,001."],
        [("b", "Dataset B: "), "divari fra italiano e spagnolo da −5,9 a +2,9 punti. Solo "
         "descrittivo: non può verificare la variazione."]], 27, gap=5)
    for y, w, label in (
        (45.3, 39.5, "Variazione del divario con istruzioni in inglese (Dataset A, IC 95% "
         "individuali)"),
        (59.8, 64, "Accuratezza con istruzioni nella lingua del quesito («locali») o in inglese "
         "(Dataset A)"),
    ):
        text(s, L + 1, y, w, 1.2, [[("b", label)]], 26, PP_ALIGN.LEFT, 0)
    s.shapes.add_picture(str(FIGURES / "accuracy_it.png"), Cm(L + 1), Cm(61.0), Cm(64), Cm(13.1))

    section(s, L, 75.1, W, 14.6, "DISCUSSIONE DEI RISULTATI", False)
    text(s, L + 0.8, 77.3, W - 1.6, 12.3, [
        [("b", "Un divario resta. "), "Con istruzioni in inglese il divario fra italiano e "
         "tedesco è in media −3,9 punti (da −7,2 a −0,8); per Llama 3.3 è −7,8 (da −15,1 a −0,7). "
         "In Claude il vantaggio del francese scende da +8,3 a +2,9 (variazione −5,4; da −9,4 a "
         "−1,3)."],
        [("b", "Meccanismo ignoto. "), "Le istruzioni chiedevano solo la lettera o le lettere. "
         "Per le risposte singole serviva la lettera esatta, tolti gli spazi esterni e tutto "
         "quello che segue il primo trattino. Sono pubblici solo i punteggi, quindi il ruolo "
         "del formato non si può misurare."],
        [("b", "Limiti. "), "Un solo benchmark per la variazione, cinque modelli, una "
         "formulazione del prompt per lingua."]], 25, gap=4)
    section(s, R, 75.1, W, 7.9, "CONCLUSIONI", True)
    text(s, R + 0.8, 77.2, W - 1.6, 5.8, [
        "In questo benchmark il divario dell’italiano dipende dal modello e dalla lingua "
        "delle istruzioni.",
        [("b", "Per una valutazione locale: provare entrambe le versioni delle istruzioni "
         "e controllare come vengono corrette le risposte.")]], 28, gap=5)
    section(s, R, 83.6, W, 6.1, "BIBLIOGRAFIA", False)
    text(s, R + 0.6, 85.8, 26.5, 3.7, [
        "[1] Strasser LM et al. JMIR Med Educ 2026;12:e81399. doi:10.2196/81399",
        "[2] Ferrazzi P et al. arXiv:2512.05658v2, 2026",
        "QR: codice, tabelle e correzioni all’abstract"], 22, gap=3)
    s.shapes.add_picture(qr_image(), Cm(R + W - 4.3), Cm(85.55), Cm(4.1), Cm(4.1))
    text(s, L, 89.9, 66, 2.6, [[("b", "Disclosure: "), "nessun conflitto di interessi. Codice "
         "scritto con l’aiuto di LLM. Aggiunti dopo l’abstract: variazioni "
         "in francese, ricampionamento congiunto, test di Wald; in A, per il divario "
         "dell’italiano con istruzioni in inglese, media dei 5 modelli invece della stima "
         "combinata. Ritirati: stima combinata di B, confronto per tipo di risposta, conclusioni "
         "su omogeneità e meccanismo, indicazione di circa 125 quesiti."]], 20, gap=0)
    # vendor leftovers of the template: hidden in print, present in the file
    for holder in (s.slide_layout, s.slide_layout.slide_master):
        for sh in list(holder.shapes):
            sh._element.getparent().remove(sh._element)
    props = prs.core_properties
    props.author = props.last_modified_by = "Diego La Gioia"
    props.title = "Poster SIIAM 2026"
    check_slide(s)
    prs.save(out)


if __name__ == "__main__":
    main(*sys.argv[1:3])
