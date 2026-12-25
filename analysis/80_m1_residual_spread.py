# -*- coding: utf-8 -*-
"""
80_m1_residual_spread.py — Makale 1: 47 sistemde düzey denetiminin eşiği 2015'ten 2025'e neden yükseliyor? (K bloğu)

Eşik 24 puandan 42'ye çıkıyor (`al_refset_thresholds.csv`). Bu betik, hatlar 47 sistemle kurulduğunda artıkların kimde büyüdüğünü sayar:
  (a) artıkların kare ortalamasının kökü, dört döngüde de bulunan 25 sistemde ve geri kalan 22 sistemde ayrı ayrı;
  (b) hattın çok altında kalan sistemler: 2025'te 25 puandan fazla altta kalanlar, 2015'te en alttaki sistem.
Durum: önceden yazılmış plan YOK. Bütün öteki sonuçlar görüldükten sonra, 25 Aralık 2026'da
eklendi. Betimseldir: aralık ya da sınama vermez. Yeni regresyon kodu yok: betik 77'nin (71'in) işlevleri.
Kapı: iki döngünün hatası (RMSE / eğim) al_refset_thresholds.csv'deki 47 sistemlik düzey satırlarıyla aynı.
Çıktı: data/derived/audit_limits/{al_residual_spread.csv, al_residual_spread_systems.csv, al_residual_spread.json}
Kullanım: python -I -X utf8 analysis/80_m1_residual_spread.py
Yazan: Claude Code (Opus 5.6), 2026-12-25.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
_s = importlib.util.spec_from_file_location("m77", HERE / "77_m1_reference_sets.py")
m77 = importlib.util.module_from_spec(_s)
_s.loader.exec_module(m77)
m71, OUT = m77.m71, m77.OUT
DORT, IKI = (2003, 2012, 2015, 2025), (2015, 2025)
SINIR = 25                                                                       # «hattın çok altı»: 2025 puanı


def main() -> None:
    data = m71.load()
    var = {y: set(m77.kes(data, y).index) for y in DORT}
    S47 = [i for i in m77.kes(data, 2025).index if i in var[2015]]
    S25 = {i for i in S47 if all(i in var[y] for y in DORT)}
    assert (len(S47), len(S25)) == (47, 25), (len(S47), len(S25))
    RT = pd.read_csv(OUT / "al_refset_thresholds.csv").set_index(["set", "audit", "cycle", "lam"]).sort_index()
    satir, sistem = [], {}
    for y in IKI:
        r, rm, sl = m77.uydur(m77.kes(data, y).loc[S47])
        r = pd.Series(np.asarray(r, float), index=S47)
        assert abs(rm / sl - RT.loc[("ortak47", "level", y, 0.0)].rmse_core) < 1e-9 and abs(r.sum()) < 1e-6, y        # kapı
        sistem[y] = r
        for ad, k in (("ortak25", [i for i in S47 if i in S25]), ("oteki22", [i for i in S47 if i not in S25]), ("ortak47", S47)):
            satir.append(dict(group=ad, cycle=y, n=len(k), rms_residual=float(np.sqrt((r[k] ** 2).mean())), rms_core=float(np.sqrt((r[k] ** 2).mean()) / sl),
                              lowest=r[k].idxmin(), lowest_residual=float(r[k].min()), n_below_25=int((r[k] < -SINIR).sum())))
    T = pd.DataFrame(satir)
    Z = pd.DataFrame({"iso3": S47, "long_standing": [i in S25 for i in S47], "residual_2015": sistem[2015].to_numpy(), "residual_2025": sistem[2025].to_numpy()}).sort_values("residual_2025")
    m71.write(T, "al_residual_spread.csv")
    m71.write(Z, "al_residual_spread_systems.csv")
    (OUT / "al_residual_spread.json").write_text(json.dumps(
        {"betik_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), "durum": "sonradan; önceden yazılmış plan yok", "sinir": SINIR,
         "2025_sinirin_altinda": Z[Z.residual_2025 < -SINIR].iso3.tolist(), "2015_en_alt": [T[(T.group == "ortak47") & (T.cycle == 2015)].lowest.iloc[0], float(sistem[2015].min())]},
        ensure_ascii=False, indent=1), encoding="utf-8")
    pd.set_option("display.width", 200, "display.max_columns", 20)
    print(T.round(2).to_string(index=False))
    print(Z.head(8).round(1).to_string(index=False))
    print("2015'in en altı:", Z.sort_values("residual_2015").head(4)[["iso3", "residual_2015"]].round(1).to_string(index=False))


if __name__ == "__main__":
    main()
