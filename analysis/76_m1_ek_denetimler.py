# -*- coding: utf-8 -*-
"""76 — Makale 1: bağımsız yeniden hesaptan sonra eklenen iki küçük denetim (sonradan, betimsel).

1) Kalıcılık: 2003, 2015 ve 2025'in üçünde de bulunan sistemlerde artık sırası, hatlar yalnız bu ortak sistemlerle
   yeniden uydurulunca. (Ana sonuç her döngünün TAM örneklemindeki sırayı kullanır; bkz. al_persistence.csv.)
2) Aktarım eğiminin kaynağı: iki hat aynı sistemlerle uydurulunca artık kendi döngüsünün çekirdeğiyle ilişkisizdir, yani
   cov(Δr, ΔC) = −cov(r25, C15) − cov(r15, C25). Eşitlik sayıyla sınanır ve iki terim yazılır.

Girdi : betik 71'in load() işlevi (tablolar); data/derived/audit_limits/al_transfer_fixed.csv (kapı)
Çıktı : data/derived/audit_limits/al_persistence_common.csv, al_transfer_terms.csv
Kullanım: python -I -X utf8 analysis/76_m1_ek_denetimler.py
"""
import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
AL = ROOT / "data" / "derived" / "audit_limits"
_s = importlib.util.spec_from_file_location("m71", ROOT / "analysis" / "71_m1_audit_limits.py")
m71 = importlib.util.module_from_spec(_s); _s.loader.exec_module(m71)


def artik(core, dom):
    return dom - np.polyval(np.polyfit(core, dom, 1), core)


def main():
    D = m71.load()
    al = lambda y: D[y][(D[y].scope == "all") & (D[y].spec == "linear")].set_index("iso3")  # noqa: E731
    # 1) ortak sistemlerle kalıcılık
    cy = (2003, 2015, 2025); g = {y: al(y) for y in cy}
    ortak = sorted(set.intersection(*(set(x.index) for x in g.values())))
    q = pd.DataFrame({f"rank_{y}": pd.Series(artik(g[y].loc[ortak].core.to_numpy(float), g[y].loc[ortak].dom.to_numpy(float)), ortak).rank(method="min").astype(int) for y in cy})
    q["n"] = len(ortak); q["lowest_fifth_all"] = (q[[f"rank_{y}" for y in cy]] / len(ortak) <= .20).all(axis=1)
    q.rename_axis("iso3").reset_index().to_csv(AL / "al_persistence_common.csv", index=False, encoding="utf-8")
    # 2) eğimin iki terimi
    a, b = al(2015), al(2025); k = [i for i in a.index if i in b.index]
    C1, I1, C2, I2 = (x.loc[k].to_numpy(float) for x in (a.core, a.dom, b.core, b.dom))
    r1, r2 = artik(C1, I1), artik(C2, I2); cov = lambda x, y: np.cov(x, y)[0, 1]  # noqa: E731
    v = np.var(C2 - C1, ddof=1); s = cov(r2 - r1, C2 - C1) / v; t1, t2 = -cov(r2, C1) / v, -cov(r1, C2) / v
    assert abs(s - (t1 + t2)) < 1e-9, (s, t1 + t2)
    fx = pd.read_csv(AL / "al_transfer_fixed.csv").set_index(["scope", "turkiye"]).loc[("all", "with")]
    assert int(fx.n) == len(k) and abs(fx.slope - s) < 1e-6, (fx.slope, s)
    pd.DataFrame([{"n": len(k), "slope_fixed": s, "from_residual2025_on_core2015": t1, "from_residual2015_on_core2025": t2}]).round(6).to_csv(AL / "al_transfer_terms.csv", index=False, encoding="utf-8")
    print(f"ortak sistem: {len(ortak)} · TUR sırası {q.loc['TUR', [f'rank_{y}' for y in cy]].tolist()} · üçünde de son beşte birde: {list(q.index[q.lowest_fifth_all])}")
    print(f"eğim {s:.3f} = {t1:.3f} (2025 artığı ile 2015 çekirdeği) + {t2:.3f} (2015 artığı ile 2025 çekirdeği) · n = {len(k)} · betik 71 ile aynı")


if __name__ == "__main__":
    main()
