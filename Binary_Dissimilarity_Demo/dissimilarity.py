"""
dissimilarity.py
----------------
Dissimilarity / similarity measures for binary variables:

  * symmetric   d_sym   = (r + s) / (q + r + s + t)
  * asymmetric  d_asym  = (r + s) / (q + r + s)
  * Jaccard     J       = q / (q + r + s)        (so d_asym = 1 - J)

where, for two binary vectors x and y of length p:
    q = #{k : x_k = 1, y_k = 1}   (both present)
    r = #{k : x_k = 1, y_k = 0}
    s = #{k : x_k = 0, y_k = 1}
    t = #{k : x_k = 0, y_k = 0}   (both absent)

Run `python dissimilarity.py` to print the worked examples of the report
and cross-check them against SciPy (if SciPy is installed).
"""
from __future__ import annotations
from typing import Sequence, Dict, List


def contingency(x: Sequence[int], y: Sequence[int]) -> Dict[str, int]:
    """Return the 2x2 contingency counts q, r, s, t for two binary vectors."""
    if len(x) != len(y):
        raise ValueError("vectors must have the same length")
    q = r = s = t = 0
    for xk, yk in zip(x, y):
        if xk not in (0, 1) or yk not in (0, 1):
            raise ValueError("vectors must be binary (0/1)")
        if xk == 1 and yk == 1:
            q += 1
        elif xk == 1 and yk == 0:
            r += 1
        elif xk == 0 and yk == 1:
            s += 1
        else:
            t += 1
    return {"q": q, "r": r, "s": s, "t": t}


def symmetric(x, y, extra_zeros: int = 0) -> float:
    """Symmetric binary dissimilarity (= normalised Hamming distance)."""
    c = contingency(x, y)
    n = c["q"] + c["r"] + c["s"] + c["t"] + extra_zeros
    return (c["r"] + c["s"]) / n if n else 0.0


def asymmetric(x, y) -> float:
    """Asymmetric binary dissimilarity (= Jaccard distance).
    Convention: 0 when q + r + s = 0 (both vectors all-zero)."""
    c = contingency(x, y)
    n = c["q"] + c["r"] + c["s"]
    return (c["r"] + c["s"]) / n if n else 0.0


def jaccard_similarity(x, y) -> float:
    """Jaccard coefficient q / (q + r + s); convention 1 if both all-zero."""
    c = contingency(x, y)
    n = c["q"] + c["r"] + c["s"]
    return c["q"] / n if n else 1.0


def mixed(x_sym, y_sym, x_asym, y_asym) -> float:
    """Gower-style dissimilarity for a record with both symmetric and asymmetric
    binary attributes:  d = (sum of mismatches over *used* attributes) / (#used attributes).
    A symmetric attribute is always used; an asymmetric one is skipped when both are 0."""
    num = sum(a != b for a, b in zip(x_sym, y_sym))
    den = len(x_sym)
    for a, b in zip(x_asym, y_asym):
        if a == 0 and b == 0:
            continue
        den += 1
        num += (a != b)
    return num / den if den else 0.0


def dissimilarity_matrix(rows: List[Sequence[int]], measure: str = "asymmetric"):
    """Full n x n dissimilarity matrix (list of lists)."""
    f = {"symmetric": symmetric, "asymmetric": asymmetric,
         "jaccard": lambda a, b: 1 - jaccard_similarity(a, b)}[measure]
    n = len(rows)
    D = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            D[i][j] = D[j][i] = f(rows[i], rows[j])
    return D


# ----------------------------------------------------------------------------
# Data used in the report
# ----------------------------------------------------------------------------
PRODUCTS = ["Bread", "Milk", "Eggs", "Butter", "Rice", "Tea", "Soap", "Sugar", "Salt", "Oil"]
CUSTOMER_A = [1, 1, 0, 1, 0, 0, 0, 0, 0, 0]
CUSTOMER_B = [1, 0, 0, 1, 1, 0, 0, 0, 0, 0]

# Han, Kamber & Pei (2012), Sec. 2.4.3 - patient records
# attributes: Fever, Cough, Test-1, Test-2, Test-3, Test-4  (Y/P = 1, N = 0)
PATIENTS = {
    "Jack": [1, 0, 1, 0, 0, 0],
    "Mary": [1, 0, 1, 0, 1, 0],
    "Jim":  [1, 1, 0, 0, 0, 0],
}


def _fmt(v): return f"{v:.4f}"


if __name__ == "__main__":
    print("=== Worked example A: two customers, 10 products ===")
    c = contingency(CUSTOMER_A, CUSTOMER_B)
    print(c, " p =", sum(c.values()))
    print("d_sym   =", _fmt(symmetric(CUSTOMER_A, CUSTOMER_B)))
    print("d_asym  =", _fmt(asymmetric(CUSTOMER_A, CUSTOMER_B)))
    print("Jaccard =", _fmt(jaccard_similarity(CUSTOMER_A, CUSTOMER_B)))
    print("\nAfter adding 90 more products nobody bought (p = 100):")
    print("d_sym   =", _fmt(symmetric(CUSTOMER_A, CUSTOMER_B, extra_zeros=90)))
    print("d_asym  =", _fmt(asymmetric(CUSTOMER_A, CUSTOMER_B)), "(unchanged)")

    print("\n=== Worked example B: patients (Han et al.) ===")
    names = list(PATIENTS)
    for i in range(3):
        for j in range(i + 1, 3):
            a, b = PATIENTS[names[i]], PATIENTS[names[j]]
            c = contingency(a, b)
            print(f"{names[i]:>4}-{names[j]:<4} {c}  d_sym={symmetric(a,b):.3f} "
                  f"d_asym={asymmetric(a,b):.3f}  J={jaccard_similarity(a,b):.3f}")
    print("\nAsymmetric matrix:")
    for row in dissimilarity_matrix(list(PATIENTS.values())):
        print(["%.2f" % v for v in row])

    print("\n=== Mixed attributes (Gender symmetric + 6 asymmetric) ===")
    gender = {"Jack": [1], "Mary": [0], "Jim": [1]}          # M = 1, F = 0
    for u, v in [("Jack", "Mary"), ("Jack", "Jim"), ("Mary", "Jim")]:
        print(f"{u}-{v}: {mixed(gender[u], gender[v], PATIENTS[u], PATIENTS[v]):.3f}")

    print("\n=== Ranking reversal (p = 10) ===")
    # pair 1: q=1,r=1,s=0,t=8   pair 2: q=4,r=2,s=1,t=3
    x1, y1 = [1,1,0,0,0,0,0,0,0,0], [1,0,0,0,0,0,0,0,0,0]
    x2, y2 = [1,1,1,1,1,1,0,0,0,0], [1,1,1,1,0,0,1,0,0,0]
    for nm, (x, y) in {"pair1": (x1, y1), "pair2": (x2, y2)}.items():
        print(nm, contingency(x, y), "d_sym=%.3f d_asym=%.3f" % (symmetric(x, y), asymmetric(x, y)))

    # ---- cross-check with SciPy ------------------------------------------------
    try:
        import random
        from scipy.spatial.distance import hamming, jaccard
        random.seed(0)
        bad = 0
        for _ in range(2000):
            p = random.randint(1, 30)
            x = [random.randint(0, 1) for _ in range(p)]
            y = [random.randint(0, 1) for _ in range(p)]
            if abs(symmetric(x, y) - hamming(x, y)) > 1e-12: bad += 1
            if abs(asymmetric(x, y) - jaccard(x, y)) > 1e-12: bad += 1
        print("\nSciPy cross-check on 2000 random pairs:",
              "ALL MATCH" if bad == 0 else f"{bad} MISMATCHES")
    except ImportError:
        print("\n(SciPy not installed - skipping cross-check)")
