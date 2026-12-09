"""Editable figure deck: one slide per figure (English), title + caption."""
import os, re
from pptx import Presentation
from pptx.util import Inches, Pt
D = os.path.dirname(os.path.abspath(__file__))
tex = open(os.path.join(D, "ione_jas.tex")).read()
stems = re.findall(r"\\begin\{figure\}.*?\\includegraphics\[[^\]]*\]\{generated/([^}]+)\.pdf\}.*?\\label\{(fig:[^}]+)\}", tex, re.S)
caps = dict(re.findall(r"\\textbf\{Figure \\ref\{(fig:[^}]+)\}\.\} ([^\n]*)", tex))
figs = [(st, caps[lab]) for st, lab in stems]
macros = dict(re.findall(r"\\newcommand\{\\(\w+)\}\{([^}]*)\}", open(os.path.join(D, "generated", "numbers.tex")).read()))
prs = Presentation(); prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
for i, (stem, cap) in enumerate(figs, 1):
    cap = re.sub(r"\\(\w+)\{\}", lambda m: macros.get(m.group(1), m.group(0)), cap)
    cap = cap.replace("$\\theta$", "θ").replace("\\%", "%").replace("$", "")
    s = prs.slides.add_slide(prs.slide_layouts[6])
    tb = s.shapes.add_textbox(Inches(0.5), Inches(0.2), Inches(12.3), Inches(0.6)); tb.text_frame.text = f"Figure {i}"
    tb.text_frame.paragraphs[0].runs[0].font.size = Pt(24); tb.text_frame.paragraphs[0].runs[0].font.bold = True
    s.shapes.add_picture(os.path.join(D, "generated", stem + ".png"), Inches(0.5), Inches(0.9), width=Inches(12.3) if "ladder" in stem or "l3" in stem else Inches(8))
    cb = s.shapes.add_textbox(Inches(0.5), Inches(6.5), Inches(12.3), Inches(0.9)); cb.text_frame.word_wrap = True
    cb.text_frame.text = f"Figure {i}. {cap}"; cb.text_frame.paragraphs[0].runs[0].font.size = Pt(14)
prs.save(os.path.join(D, "ione_jas_figures.pptx")); print(len(figs), "slides")
