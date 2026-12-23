# -*- coding: utf-8 -*-
"""
71b_m1_audit_limits_ek.py — Makale 1: betik 71'e sonradan ek denetimler (E bloğu).

Ön-belirleme belgesinin §E'si (A–D görüldükten SONRA yazıldı). E1 sabit başvuru kümesi · E2 kalıcılık · E3 gerçek kazançta yanlış işaret.
Girdi: betik 71 load(); data/derived/audit_limits/al_transfer.csv
Çıktı: data/derived/audit_limits/{al_fixed_set.csv, al_persistence.csv, al_genuine_gain.csv}
Kullanım: python -I -X utf8 analysis/71b_m1_audit_limits_ek.py
Yazan: Claude Code (Opus 5.6), 2026-12-23.
"""
from __future__ import annotations

import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
_s = importlib.util.spec_from_file_location("m71", HERE / "71_m1_audit_limits.py")
m = importlib.util.module_from_spec(_s)
_s.loader.exec_module(m)


def cut(data, y, sc="all", sp="linear"):
    return data[y][(data[y].scope == sc) & (data[y].spec == sp)].set_index("iso3")


def main() -> None:
    data = m.load()
    R = {y: cut(data, y) for y in (2003, 2012, 2015, 2025)}
    rows = []
    sets = {"25_dort_dongu": sorted(set.intersection(*(set(R[y].index) for y in R))),
            "47_2015_2025": sorted(set(R[2015].index) & set(R[2025].index))}
    for lab, S in sets.items():
        for y in (R if lab.startswith("25") else (2015, 2025)):
            g = R[y].loc[S]
            r, rm, sl, r2 = m.fit(g.core.to_numpy(float), g.dom.to_numpy(float), "linear")
            i = S.index("TUR")
            rows.append(dict(set=lab, cycle=y, n=len(S), tur_residual=r[i], tur_sd=r[i] / rm, tur_rank=int((r < r[i]).sum()) + 1,
                             rmse=rm, slope=float(sl[0]), r2=r2))
    F1 = pd.DataFrame(rows)
    m.write(F1, "al_fixed_set.csv")

    S = sorted(set(R[2003].index) & set(R[2015].index) & set(R[2025].index))
    P = pd.DataFrame({y: (R[y].residual.rank(method="min") / len(R[y])).loc[S] for y in (2003, 2015, 2025)})
    P["mean"] = P.mean(axis=1)
    P["max"] = P[[2003, 2015, 2025]].max(axis=1)
    P["mean_rank"] = P["mean"].rank(method="min")
    m.write(P.reset_index(names="iso3"), "al_persistence.csv")

    tr = pd.read_csv(m.OUT / "al_transfer.csv")
    out = []
    lams = m.LAMS
    for sc in ("all", "oecd"):
        a, b = cut(data, 2015, sc), cut(data, 2025, sc)
        _, _, sl, _ = m.fit(b.core.to_numpy(float), b.dom.to_numpy(float), "linear")
        g = float(tr[(tr.pair == "2015->2025") & (tr.scope == sc) & (tr.spec == "linear") & (tr.turkiye == "with")].slope.iloc[0])
        tau = float(sl[0]) + g
        m.LAMS = [tau]
        com, F = m.inject_change(b, a.residual, a.resid_sd, a.core, "linear")
        L = m.inject_level(b.core.to_numpy(float), b.dom.to_numpy(float), "linear", 1.0)
        m.LAMS = lams
        for q, f in {**F, "level": L}.items():
            sh = f[0].mean(axis=0)
            out += [dict(audit=q, scope=sc, tau=tau, slope25=float(sl[0]), delta=int(d), n=f.shape[1], share=float(sh[k]))
                    for k, d in enumerate(m.DELTAS)]
    G = pd.DataFrame(out)
    m.write(G, "al_genuine_gain.csv")

    pd.set_option("display.width", 220, "display.max_columns", 30)
    print(F1.round(3).to_string(index=False))
    print("üç döngü n =", len(S), "| üçünde de en alt %20:", list(P.index[P["max"] <= 0.20]), "| %25:", list(P.index[P["max"] <= 0.25]))
    print(P.sort_values("mean").head(6).round(3).to_string())
    print(G[G.delta.isin([0, 20, 30, 40, 50, 60])].pivot_table(index=["scope", "audit", "tau"], columns="delta", values="share").round(3).to_string())


if __name__ == "__main__":
    main()
