"""Build the editable DOCX from ione_jas.tex via pandoc (native OMML equations).
Requires a prior LaTeX/BibTeX run (ione_jas.bbl) so that reference numbering is identical."""
import os, re, subprocess
D = os.path.dirname(os.path.abspath(__file__))
orig = open(os.path.join(D, "ione_jas.tex")).read()
tex = re.sub(r"\\input\{(generated/[^}]+)\}", lambda m: open(os.path.join(D, m.group(1))).read(), orig)
tex = tex.replace("\\input{generated/numbers.tex}", "").replace("\\input{glyphtounicode}\\pdfgentounicode=1", "")
for kind, pre in (("fig", "Figure"), ("tab", "Table")):
    env = "figure" if kind == "fig" else "table"
    labs = re.findall(r"\\begin\{" + env + r"\}\[.\].*?\\label\{(" + kind + r":[^}]+)\}", tex, re.S)
    for i, lab in enumerate(labs, 1):
        tex = tex.replace(f"{pre}~\\ref{{{lab}}}", f"{pre} {i}").replace(f"{pre} \\ref{{{lab}}}", f"{pre} {i}")
        tex = re.sub(r"\\caption\{([^\n]*?)\}\\label\{" + re.escape(lab) + r"\}", lambda m: "\\caption{" + f"{pre} {i}. " + m.group(1) + "}", tex)
tex = re.sub(r"\\begin\{table\}\[[tp]\]\\centering\\(?:small|scriptsize)\n\\caption\{([^\n]*)\}\n(.*?)\\end\{table\}",
             lambda m: "\\noindent\\textbf{" + m.group(1).split(". ", 1)[0] + ".} " + m.group(1).split(". ", 1)[1] + "\n\n" + m.group(2), tex, flags=re.S)
tex = tex.replace("\\refstepcounter{figure}", "").replace("\\medskip Figure \\thefigure", "")
tex = re.sub(r"\\label\{fig:([^}]+)\}", "", tex)
tex = re.sub(r"\\includegraphics\[[^\]]*\]\{generated/([^}]+)\.pdf\}", r"\\includegraphics{generated/\1.png}", tex)
tex = re.sub(r"\\label\{eq:[^}]+\}", "", tex).replace("\\textstyle", "")
tex = tex.replace("\\addlinespace", "").replace("\\toprule", "\\hline").replace("\\midrule", "\\hline").replace("\\bottomrule", "\\hline")
bbl = open(os.path.join(D, "ione_jas.bbl")).read()
items = re.findall(r"\\bibitem\[[^\]]*\]\{([^}]+)\}(.*?)(?=\\bibitem|\\end\{thebibliography\})", bbl, re.S)
num = {k: i for i, (k, _) in enumerate(items, 1)}
def cite(m):
    ns = sorted(num[k.strip()] for k in m.group(1).split(","))
    out, i = [], 0
    while i < len(ns):
        j = i
        while j + 1 < len(ns) and ns[j + 1] == ns[j] + 1:
            j += 1
        out.append(f"{ns[i]}--{ns[j]}" if j - i >= 2 else ",".join(map(str, ns[i:j + 1])))
        i = j + 1
    return "[" + ",".join(out) + "]"
tex = re.sub(r"\\cite\{([^}]+)\}", cite, tex)
def clean(b):
    b = re.sub(r"\\newblock\s*", " ", b)
    b = re.sub(r"\\(?:doi|url)\{([^}]*)\}", r"doi:\1", b)
    b = re.sub(r"\\href\{[^}]*\}\{([^}]*)\}", r"\1", b)
    return re.sub(r"\s+", " ", b).strip()
refs = "\\section*{References}\n\\begin{enumerate}\n" + "\n".join("\\item " + clean(b) for _, b in items) + "\n\\end{enumerate}\n"
tex = tex.replace("\\bibliographystyle{unsrtnat}\n\\bibliography{ione_jas}", refs)
src = os.path.join(D, "_docx_source.tex")
open(src, "w").write(tex)
subprocess.run(["pandoc", src, "-s", "--resource-path", D, "-o", os.path.join(D, "ione_jas.docx")], check=True, cwd=D)
os.remove(src)
print("ok", len(items), "references")

# Post-process tables: fit to text width, small font (pandoc leaves them unsized)
from docx import Document
from docx.shared import Pt, Cm
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
doc = Document(os.path.join(D, "ione_jas.docx"))
for t in doc.tables:
    tblPr = t._tbl.tblPr
    for el in tblPr.findall(qn("w:tblW")) + tblPr.findall(qn("w:tblLayout")):
        tblPr.remove(el)
    w = OxmlElement("w:tblW"); w.set(qn("w:w"), "5000"); w.set(qn("w:type"), "pct"); tblPr.append(w)
    ncol = max(len(r._tr.tc_lst) for r in t.rows)
    for row in t.rows:
        for c in row.cells:
            c.width = Cm(16.0 / ncol)
            for p in c.paragraphs:
                for r in p.runs:
                    r.font.size = Pt(7 if ncol > 5 else 9)
for par in list(doc.paragraphs):
    txt = par.text.strip()
    if re.match(r"Table \d+\.", txt) or txt == "Figure captions" or par._p.findall(".//" + qn("w:drawing")):
        par.paragraph_format.page_break_before = True
doc.save(os.path.join(D, "ione_jas.docx"))
print("tables fitted:", len(doc.tables))
