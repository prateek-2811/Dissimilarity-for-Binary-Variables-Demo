# Dissimilarity for Binary Variables – Symmetric, Asymmetric & Jaccard

Step-by-step animation + report for the *Applied Machine Learning (CSAI2017P)* mid-semester assignment (UPES).

For two binary vectors, count

| | B = 1 | B = 0 |
|---|---|---|
| **A = 1** | q | r |
| **A = 0** | s | t |

| Measure | Formula |
|---|---|
| Symmetric dissimilarity | `d = (r + s) / (q + r + s + t)` |
| Asymmetric dissimilarity | `d = (r + s) / (q + r + s)` |
| Jaccard coefficient | `J = q / (q + r + s)`, so `d_J = 1 - J = d_asym` |

## Contents

| File | What it is |
|---|---|
| `index.html` | **Interactive animation** (plain HTML/CSS/JavaScript, no install). Scans the attributes one by one, fills the contingency table, plugs the counts into the formulas, shows the dissimilarity matrix. |
| `animation.py` | Matplotlib animation: exports `demo.gif` or opens a live window with a slider. |
| `dissimilarity.py` | The measures in Python + the worked examples of the report, cross-checked against SciPy. |
| `demo.gif` | Pre-rendered output of `animation.py`. |
| `screenshots/` | The four key frames used in the report. |
| `report/` | Overleaf/LaTeX source (`main.tex`, `figures/`) and the compiled `main.pdf`. `make_figures.py` regenerates the matplotlib figures. |

## Run it

**Web version** – open `index.html` in a browser (or `python -m http.server` and visit <http://localhost:8000>).
Click any 0/1 cell to edit the data, choose objects A and B, press **Next / Play** (arrow keys also work), change the highlighted measure, and use the slider to add hidden attributes where both objects are 0 (this reproduces the "symmetric collapses, asymmetric does not" effect).

**Live demo (GitHub Pages):** enable *Settings → Pages → Deploy from branch → main / root*, then open
`https://<your-username>.github.io/<repo-name>/`.

**Python version**

```bash
pip install -r requirements.txt
python animation.py                                    # -> demo.gif
python animation.py --show                             # live window + slider
python animation.py --preset patients --a Jack --b Jim
python animation.py --a 1,1,0,1,0,0 --b 1,0,0,1,1,0 --extra 40
python dissimilarity.py                                # prints + verifies all numbers
```

## Example (report, Part A)

Shopper A = {Bread, Milk, Butter}, shopper B = {Bread, Butter, Rice}, 10 products:
`q=2, r=1, s=1, t=6` → symmetric **0.20**, asymmetric **0.50**, Jaccard similarity **0.50**.
Add 90 products nobody bought: symmetric drops to **0.02**, asymmetric stays **0.50**.

## Reference

J. Han, M. Kamber, J. Pei, *Data Mining: Concepts and Techniques*, 3rd ed., Morgan Kaufmann, 2012, §2.4.3.
