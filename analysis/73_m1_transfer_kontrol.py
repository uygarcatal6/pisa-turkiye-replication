# -*- coding: utf-8 -*-
"""
73_m1_transfer_kontrol.py — Makale 1: aktarım eğimi artığın tanımından mı doğuyor? (Ön-belirleme §F)

F1 sabit örneklemde (47; OECD 35) yeniden uydurulan artıklarla eğim · F2 öteki döngünün çekirdek katsayısı · F3 sayımlar ·
F4 işaretleme eşiği 0,05 ve 0,20 · F5 Şanghay eklenince 2012 mode karşılaştırması.
Girdi: betik 71 load()
Çıktı: data/derived/audit_limits/{al_transfer_fixed.csv, al_other_cycle.csv, al_alpha.csv, al_mode2012_qcn.csv, al_counts.json}
Kullanım: python -I -X utf8 analysis/73_m1_transfer_kontrol.py
Yazan: Claude Code (Opus 5.6), 2026-12-23.
"""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

HERE = Path(__file__).resolve().parent
_s = importlib.util.spec_from_file_location("m71", HERE / "71_m1_audit_limits.py")
m = importlib.util.module_from_spec(_s)
_s.loader.exec_module(m)


def hc3(X: np.ndarray, y: np.ndarray):
    """OLS + HC3; t dağılımı, serbestlik n − k."""
    n, k = X.shape
    XtXi = np.linalg.inv(X.T @ X)
    b = XtXi @ X.T @ y
    e = y - X @ b
    h = np.einsum("ij,jk,ik->i", X, XtXi, X)
    V = XtXi @ (X.T * (e / (1 - h)) ** 2) @ X @ XtXi
    se = np.sqrt(np.diag(V))
    q = stats.t.ppf(.975, n - k)
    return b, b - q * se, b + q * se


def alpha_check(data) -> pd.DataFrame:
    L, A = m.LAMS, m.ALPHA
    m.LAMS, out = [0.0], []
    a, b = (data[y][(data[y].scope == "all") & (data[y].spec == "linear")].set_index("iso3") for y in (2015, 2025))
    for al in (0.05, 0.10, 0.20):
        m.ALPHA = al
        for y in m.CYCLES:
            g = data[y][(data[y].scope == "all") & (data[y].spec == "linear")]
            sh = m.inject_level(g.core.to_numpy(float), g.dom.to_numpy(float), "linear", 1.0)[0].mean(axis=0)
            out.append(dict(alpha=al, audit="level", cycle=y, n=len(g), s0=sh[0], s24=sh[24], d50=m.thr(sh, .5), d80=m.thr(sh, .8)))
        com, F = m.inject_change(b, a.residual, a.resid_sd, a.core, "linear")
        for q in ("uncond_pts", "uncond_rmse", "cond_press_rmse", "cond_press_pts"):
            sh = F[q][0].mean(axis=0)
            out.append(dict(alpha=al, audit=q, cycle=2025, n=len(com), s0=sh[0], s24=sh[24], d50=m.thr(sh, .5), d80=m.thr(sh, .8)))
    m.LAMS, m.ALPHA = L, A
    return pd.DataFrame(out)


def shanghai(data) -> pd.DataFrame:
    g = pd.read_csv(m.MECH / "mode_gap_2012.csv", encoding="utf-8-sig").set_index("iso3")
    ps = data[2012][(data[2012].scope == "all") & (data[2012].spec == "linear")].set_index("iso3").dom.copy()
    ps["QCN"] = 536.0                                               # OECD (2014), Volume V, s. 54: 536 (3,3)
    out = []
    for lab, S in (("31", [i for i in g.index if i != "QCN"]), ("32_with_QCN", list(g.index))):
        for mode in ("paper", "computer"):
            c = g.loc[S, [f"math_{mode}", f"read_{mode}"]].mean(axis=1).to_numpy(float)
            r, rm, sl, r2 = m.fit(c, ps.loc[S].to_numpy(float), "linear")
            sh = m.inject_level(c, ps.loc[S].to_numpy(float), "linear", 1.0)[0].mean(axis=0)
            out.append(dict(set=lab, mode=mode, n=len(S), rmse=rm, r2=r2, slope=float(sl[0]), d80=m.thr(sh, .8), s24=float(sh[24]),
                            qcn_residual=float(r[S.index("QCN")]) if "QCN" in S else np.nan))
    return pd.DataFrame(out)


def main() -> None:
    data = m.load()
    F1, F2 = [], []
    J = {}
    for sc in ("all", "oecd"):
        a, b = (data[y][(data[y].scope == sc) & (data[y].spec == "linear")].set_index("iso3") for y in (2015, 2025))
        S0 = sorted(set(a.index) & set(b.index))
        for lab, S in (("with", S0), ("without_TUR", [i for i in S0 if i != "TUR"])):
            c0, c1 = a.loc[S].core.to_numpy(float), b.loc[S].core.to_numpy(float)
            d0, d1 = a.loc[S].dom.to_numpy(float), b.loc[S].dom.to_numpy(float)
            r0, r1 = m.fit(c0, d0, "linear")[0], m.fit(c1, d1, "linear")[0]
            assert abs(np.corrcoef(r0, c0)[0, 1]) < 1e-9 and abs(np.corrcoef(r1, c1)[0, 1]) < 1e-9
            o = np.ones(len(S))
            q, lo, hi = hc3(np.column_stack([o, c1 - c0]), r1 - r0)
            F1.append(dict(scope=sc, turkiye=lab, n=len(S), slope=q[1], lo95=lo[1], hi95=hi[1], r=np.corrcoef(r1 - r0, c1 - c0)[0, 1]))
            for dom, y, own, oth in (("2025", d1, c1, c0), ("2015", d0, c0, c1)):
                q, lo, hi = hc3(np.column_stack([o, own, oth]), y)
                F2.append(dict(scope=sc, turkiye=lab, domain=dom, n=len(S), own_core=q[1], other_core=q[2], other_lo95=lo[2], other_hi95=hi[2]))
        if sc == "all":
            dc = (b.loc[S0].core - a.loc[S0].core).sort_values(ascending=False)
            J["dC_2015_2025"] = dict(n=len(dc), top5={k: round(float(v), 2) for k, v in dc.head(5).items()}, median=round(float(dc.median()), 2),
                                     mean=round(float(dc.mean()), 2), n_up=int((dc > 0).sum()), n_up_10=int((dc >= 10).sum()), min=round(float(dc.min()), 2))
    per = {y: sorted(set(data[y][(data[y].scope == "all") & (data[y].spec == "linear")].iso3)) for y in data}
    U = sorted(set().union(*per.values()))
    J["systems"] = dict(per_cycle={str(y): len(v) for y, v in per.items()}, union=len(U), union_not_2025=[i for i in U if i not in per[2025]])
    m.write(pd.DataFrame(F1), "al_transfer_fixed.csv")
    m.write(pd.DataFrame(F2), "al_other_cycle.csv")
    (m.OUT / "al_counts.json").write_text(json.dumps(J, ensure_ascii=False, indent=1), encoding="utf-8")
    AC, SH = alpha_check(data), shanghai(data)
    m.write(AC, "al_alpha.csv")
    m.write(SH, "al_mode2012_qcn.csv")
    print(AC.round(3).to_string(index=False))
    print(SH.round(3).to_string(index=False))
    print(pd.DataFrame(F1).round(3).to_string(index=False))
    print(pd.DataFrame(F2).round(3).to_string(index=False))
    print(json.dumps(J, ensure_ascii=False))


if __name__ == "__main__":
    main()
