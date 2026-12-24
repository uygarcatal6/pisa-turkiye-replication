# -*- coding: utf-8 -*-
"""
78_m1_detail_outputs.py — Makale 1: iki eski sonucun ayrıntısını dosyaya yazar. Yeni analiz değildir.

(a) D bloğu (betik 71 mode2012): 31 sistemin 2012 artıkları, kâğıt ve bilgisayar çekirdeğiyle, sistem sistem.
(b) H5 bloğu (betik 77): gerçek kazanç senaryolarının 0–100 puan arasındaki tam eğrileri (Şekil 3a); 47 ortak sistem.
(c) Aktarım eğiminin nokta grafiği için H bloğunun ΔI ve ΔC değerleri, 47 sistem (Şekil S1).
Kapılar: (a) RMSE'ler al_mode2012.csv ile; (b) ızgara noktaları al_gain_scenarios.csv ile; (c) eğim al_transfer_rate.csv ile aynı.
Çıktı: data/derived/audit_limits/{al_mode2012_systems.csv, al_gain_curves.csv, al_change_points.csv}
Kullanım: python -I -X utf8 analysis/78_m1_detail_outputs.py
Yazan: Claude Code (Opus 5.6), 2026-12-23.
"""
from __future__ import annotations

import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
_s = importlib.util.spec_from_file_location("m77", HERE / "77_m1_reference_sets.py")
m77 = importlib.util.module_from_spec(_s)
_s.loader.exec_module(m77)
m71, OUT = m77.m71, m77.OUT


def main() -> None:
    data = m71.load()

    # ---- (a) 2012 artıkları, iki çekirdekle
    g = pd.read_csv(m71.MECH / "mode_gap_2012.csv", encoding="utf-8-sig").set_index("iso3")
    dom = m77.kes(data, 2012).dom
    com = [i for i in g.index if i in dom.index]
    esk = pd.read_csv(OUT / "al_mode2012.csv").set_index(["core", "mode"])
    t = pd.DataFrame(index=pd.Index(com, name="iso3"))
    for k in ("paper", "computer"):
        c = g.loc[com, [f"math_{k}", f"read_{k}"]].mean(axis=1).to_numpy(float)
        r, rm, _, _ = m71.fit(c, dom.loc[com].to_numpy(float), "linear")
        assert abs(rm - esk.loc[("math+reading", k)].rmse) < 1e-9, k                                   # Kapı a
        t[f"core_{k}"], t[f"residual_{k}"] = c, r
        t[f"rank_low_{k}"] = pd.Series(r, index=com).rank(method="min").astype(int)
    m71.write(t.reset_index().sort_values("residual_paper"), "al_mode2012_systems.csv")

    # ---- (b) gerçek kazanç eğrileri
    a, b = m77.kes(data, 2015), m77.kes(data, 2025)
    b = b.loc[[i for i in b.index if i in a.index]]
    _, _, sl = m77.uydur(b)
    _, F = m77.degisim(a, b, [sl + q for q in m77.G_GRID])
    sen = pd.read_csv(OUT / "al_gain_scenarios.csv").set_index(["set", "audit", "g"])
    rows = []
    for k in m77.KEYS:
        for q, gg in enumerate(m77.G_GRID):
            s = F[k][q].mean(axis=0)
            for d in (0, 10, 15, 20, 24, 30, 40, 50, 60):
                assert abs(s[d] - sen.loc[("ortak47", k, gg)][f"s{d}"]) < 1e-12, (k, gg, d)             # Kapı b
            rows += [dict(audit=k, g=gg, tau=sl + gg, n=F[k].shape[1], delta=d, share=float(s[d])) for d in range(101)]
    m71.write(pd.DataFrame(rows), "al_gain_curves.csv")

    # ---- (c) ΔI ve ΔC
    p = pd.DataFrame({"dC": b.core - a.core.loc[b.index], "dI": b.dom - a.dom.loc[b.index], "core2015": a.core.loc[b.index]})
    X = np.column_stack([np.ones(len(p)), p.dC, p.core2015])
    tau = np.linalg.lstsq(X, p.dI.to_numpy(float), rcond=None)[0][1]
    assert abs(tau - pd.read_csv(OUT / "al_transfer_rate.csv").set_index("set").loc["ortak47"].tau) < 1e-9   # Kapı c
    m71.write(p.reset_index(), "al_change_points.csv")
    print("kapılar geçti;", len(t), "sistem (2012),", len(rows), "eğri noktası,", len(p), "sistem (değişim)")


if __name__ == "__main__":
    main()
