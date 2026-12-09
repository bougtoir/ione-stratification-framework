"""Write ione_jas.bib from Crossref-verified metadata (jas/bib/crossref_verified.json)."""
import json, os, re
D = os.path.dirname(__file__)
meta = json.load(open(os.path.join(D, "..", "bib", "crossref_verified.json")))
def esc(s):
    s = re.sub(r"<[^>]+>", "", s or "").strip()
    s = re.sub(r"\s+", " ", s)
    return s.replace("&", r"\&").replace("—", "--")
# Crossref returns no authors for these two Econometrica records.
MISSING_AUTHORS = {"stoye2009": [("Stoye", "Jörg")],
                   "romano2010": [("Romano", "Joseph P."), ("Shaikh", "Azeem M.")]}
# Protect capitalisation of proper names and acronyms from sentence-casing by BibTeX.
TITLE_CASE = {"? Updating": "? {U}pdating", "(PATH)": "({PATH})", "Covid-19": "{COVID-19}",
              "COVID-19": "{COVID-19}", "ISIS-2": "{ISIS-2}", "SciPy": "{SciPy}",
              "Python": "{Python}", "NumPy": "{NumPy}", "Bayesian": "{B}ayesian"}
out = []
for k, m in meta.items():
    if "error" in m:
        continue
    groups = {"recovery2021": "{The RECOVERY Collaborative Group}",
              "react2020": "{WHO Rapid Evidence Appraisal for COVID-19 Therapies (REACT) Working Group}"}
    people = [(f.title() if f.isupper() else f, g) for f, g in m["authors"] if f] or MISSING_AUTHORS.get(k, [])
    people = people[:6] + [("others", "")] if len(people) > 6 else people
    auth = groups.get(k) or " and ".join(f"{f}, {g}" if g else f for f, g in people)
    if k == "isis2_1988":
        auth = "{ISIS-2 (Second International Study of Infarct Survival) Collaborative Group}"
    title = esc(m["title"])
    for old, new in TITLE_CASE.items():
        title = title.replace(old, new)
    if title.isupper():
        title = title.capitalize().replace("isis-2", "ISIS-2")
    fields = dict(author=auth, title="{" + title + "}", journal=esc(m["journal"]), year=str(m["year"]),
                  volume=m.get("volume") or "", number=m.get("issue") or "", pages=(m.get("page") or "").replace("-", "--"),
                  doi=m["doi"])
    body = ",\n".join(f"  {a} = {{{v}}}" if a != "title" else f"  {a} = {v}" for a, v in fields.items() if v)
    out.append(f"@article{{{k},\n{body}\n}}")
out.append("""@book{manski2003,
  author = {Manski, Charles F.},
  title = {Partial Identification of Probability Distributions},
  publisher = {Springer}, address = {New York}, year = {2003},
  doi = {10.1007/b97478}
}""")
out.append("""@book{king1997,
  author = {King, Gary},
  title = {A Solution to the Ecological Inference Problem: Reconstructing Individual Behavior from Aggregate Data},
  publisher = {Princeton University Press}, address = {Princeton}, year = {1997}
}""")
open(os.path.join(D, "ione_jas.bib"), "w").write("\n\n".join(out) + "\n")
print(len(out))
