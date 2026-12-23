# -*- coding: utf-8 -*-
"""
75b_m1_mode_bootstrap.py — Makale 1: 2012 mode karşılaştırmasının (D bloğu) aralıkları.

Ön-belirleme: analysis/ONBELIRLEME_DENETIM_SINIRLARI_2026-12-23.md, G2. Betik 75'in level_share/tara işlevlerini kullanır; çekiliş
kâğıt ve bilgisayar çekirdeği için ortaktır (eşli). Kapı: çekilişsiz Δ80 ve RMSE, al_mode2012.csv ile aynı olmalı.
Çıktı: data/derived/audit_limits/al_mode2012_boot.csv
Kullanım: python -I -X utf8 analysis/75b_m1_mode_bootstrap.py
Yazan: Claude Code (Opus 5.6), 2026-12-23.
"""
import importlib.util
import os
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
D = ROOT / "data" / "derived"
OUT = D / "audit_limits"
s = importlib.util.spec_from_file_location("m75", ROOT / "analysis" / "75_m1_threshold_bootstrap.py")
m75 = importlib.util.module_from_spec(s)
s.loader.exec_module(m75)
B = 10000


def rmse(c, y):
    X = m75.design(c, "linear")
    r = y - X @ np.linalg.lstsq(X, y, rcond=None)[0]
    return float(np.sqrt(r @ r / (len(y) - 2)))


def d80(c, y): return m75.tara(lambda dl, b: m75.level_share(c, y, "linear", dl, b))["level"][1]


m = pd.read_csv(D / "mechanisms" / "mode_gap_2012.csv", encoding="utf-8-sig").set_index("iso3")
g = m75.m71().load()[2012]
g = g[(g.scope == "all") & (g.spec == "linear")].set_index("iso3")
com = [i for i in m.index if i in g.index]
y = g.dom.loc[com].to_numpy(float)
ref = pd.read_csv(OUT / "al_mode2012.csv").set_index(["core", "mode"])
p = lambda x: np.percentile(x, [2.5, 97.5], method="nearest")  # noqa: E731
sat = []
for hi, (lab, cols) in enumerate((("math+reading", ("math", "read")), ("math", ("math",)))):
    C = {k: np.mean([m.loc[com, f"{q}_{k}"].to_numpy(float) for q in cols], axis=0) for k in ("paper", "computer")}
    for k in C:
        assert d80(C[k], y) == ref.loc[(lab, k)].d80 and abs(rmse(C[k], y) - ref.loc[(lab, k)].rmse) < 1e-9, (lab, k)      # KAPI
    L = []
    for b in range(B):
        ix = np.random.default_rng([m75.SEED, 100 + hi, b]).integers(0, len(com), len(com))
        a, c = d80(C["paper"][ix], y[ix]), d80(C["computer"][ix], y[ix])
        L.append((a, c, a - c, 1 - (rmse(C["computer"][ix], y[ix]) / rmse(C["paper"][ix], y[ix])) ** 2))
    L = np.array(L)
    r = {k: ref.loc[(lab, k)] for k in C}
    nokta = (r["paper"].d80, r["computer"].d80, r["paper"].d80 - r["computer"].d80, 1 - (r["computer"].rmse / r["paper"].rmse) ** 2)
    for j, ad in enumerate(("d80_paper", "d80_computer", "d80_difference", "variance_removed")):
        lo, hi_ = p(L[:, j])
        sat.append(dict(core=lab, quantity=ad, n=len(com), estimate=nokta[j], lo95=lo, hi95=hi_, B=B))
T = pd.DataFrame(sat)
t = OUT / "al_mode2012_boot.tmp"
T.to_csv(t, index=False, encoding="utf-8")
os.replace(t, OUT / "al_mode2012_boot.csv")
print("kapı geçti")
print(T.round(3).to_string(index=False))
