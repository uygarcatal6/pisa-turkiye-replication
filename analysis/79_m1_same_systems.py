# -*- coding: utf-8 -*-
"""
79_m1_same_systems.py — Makale 1: iki kıyasın aynı sistemlerle sınanması (J bloğu)

Soru 1: 2022'nin (yaratıcı düşünme) yüksek eşiği katılımcılardan mı, alandan mı? 25 sistemlik kümenin yalnız 19'u 2022'ye katıldı.
  (a) beş döngüde de bulunan 19 sistem; (b) 2015, 2022 ve 2025'te bulunan 38 sistem; düzey denetimi.
Soru 2: değişim denetiminin eşiği düzey denetimininkinden yüksek; ama biri 47, öteki 25 sistemle verildi. Aynı 25 sistemde de öyle mi?
  (c) 25 sistemde 2015→2025 değişim denetimleri, iki hat da bu 25 sistemle; (d) 25 ve 47 sistemde değişimin Δ80'i eksi 2025 düzey
  denetimininki, aynı çekilişlerde. Fark betik 77'nin eşlemeli farkları gibi alınır: iki eşik de 150'nin ötesindeyse fark tanımsızdır.
Durum: önceden yazılmış plan YOK. Öteki bütün sonuçlar görüldükten sonra, sonuçların açıklaması denetlenirken kuruldu; (a) ve (b)'nin nokta
değerleri bir deneme hesabında, (c)'nin koşullu eşiği ayrı yazılmış bir yeniden hesapta bu betikten önce görüldü; (d), (c)'nin sonucu görülünce eklendi.
Yeni enjeksiyon kodu yok: betik 77'nin (71 ve 75'in) işlevleri; yalnız kümeler değişir. 19 sistemde en çok bir sistem işaretlenebilir
(2/19 > 0,10): eşikler öteki kümelerle kıyaslanmaz, regresyonun hatası (RMSE / eğim) kıyaslanır.
Kapılar: (1) 2022, bütün katılımcılar: RMSE ve eğim al_fit.csv ile aynı; (2) çekilişsiz betik 75 eğrileri betik 71'inkilerle birebir;
(3) 2025 düzey denetiminin aralığı, 25 ve 47 sistem, betik 77'ninkiyle aynı (aynı çekilişler).
Çıktı: data/derived/audit_limits/{al_same_systems.csv, al_same_systems_change.csv, al_same_systems_paired.csv, al_same_systems.json}
Kullanım: python -I -X utf8 analysis/79_m1_same_systems.py [--B 10000] [--isci 8]
Yazan: Claude Code (Opus 5.6), 2026-12-23.
"""
from __future__ import annotations

import os

for _k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_k, "1")

import argparse
import hashlib
import importlib.util
import json
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
_s = importlib.util.spec_from_file_location("m77", HERE / "77_m1_reference_sets.py")
m77 = importlib.util.module_from_spec(_s)
_s.loader.exec_module(m77)
m71, OUT = m77.m71, m77.OUT
BES, UC = (2003, 2012, 2015, 2022, 2025), (2015, 2022, 2025)
ESIT_PC = (2003, 2015, 2025)                                                     # problem çözme, iki bölüm aynı kipte


def is_parcasi(arg):
    """Windows'ta alt süreç yalnız ana dosyanın işlevlerini adıyla bulabilir; asıl iş m77.parti'de."""
    return m77.parti(arg)


def hata(c, y):
    """Satır başına bir küme: RMSE / eğim (çekirdek puanı). c, y: (..., n). Eğim sıfır ya da altındaysa şişme artığı düşürmez: hata sonsuz."""
    n = c.shape[-1]
    cm, ym = c - c.mean(-1, keepdims=True), y - y.mean(-1, keepdims=True)
    b = (cm * ym).sum(-1) / (cm ** 2).sum(-1)
    rm = np.sqrt(((ym - b[..., None] * cm) ** 2).sum(-1) / (n - 2))
    return np.where(b > 0, rm / np.where(b > 0, b, 1.0), np.inf)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--B", type=int, default=10000)
    ap.add_argument("--isci", type=int, default=8)
    a_ = ap.parse_args()
    t0 = time.time()
    data = m71.load()
    var = {y: set(m77.kes(data, y).index) for y in BES}
    S19 = [i for i in m77.kes(data, 2025).index if all(i in var[y] for y in BES)]
    S38 = [i for i in m77.kes(data, 2025).index if all(i in var[y] for y in UC)]
    S25 = [i for i in m77.kes(data, 2025).index if all(i in var[y] for y in BES if y != 2022)]
    assert (len(S19), len(S38), len(S25)) == (19, 38, 25), (len(S19), len(S38), len(S25))

    # ---- Kapı 1
    f22 = pd.read_csv(OUT / "al_fit.csv").set_index(["scope", "cycle"]).loc[("all", 2022)]
    _, rm, sl = m77.uydur(m77.kes(data, 2022))
    assert abs(rm - f22.rmse) < 1e-9 and abs(sl - f22.slope) < 1e-9

    H = [("level", "ortak19", S19, y) for y in BES] + [("level", "ortak38", S38, y) for y in UC]
    V = [m77.veri(h, data) for h in H]
    rows = []
    for h, v in zip(H, V):
        _, ad, S, y = h
        g = m77.kes(data, y).loc[S]
        r, rm, sl = m77.uydur(g)
        F = m77.egriler([0.0, .25], m71.inject_level, v[0], v[1], "linear", sl if y == 2022 else 1.0)      # 2022: λ eğime göre (betik 71 gibi)
        S75, es = m77.paylar(h, v, tam=True)
        s0, s25 = F[0].mean(axis=0), F[1].mean(axis=0)
        assert np.abs(s0 - S75["level"]).max() < 1e-9 and (m71.thr(s0, .5), m71.thr(s0, .8)) == tuple(es["level"]), (ad, y)      # Kapı 2
        assert abs(hata(v[0], v[1]) - rm / sl) < 1e-9, (ad, y)
        rows.append(dict(set=ad, cycle=y, n=len(S), rmse=rm, slope=sl, r2=1 - float((r ** 2).sum() / ((g.dom - g.dom.mean()) ** 2).sum()), rmse_core=rm / sl,
                         d50=m71.thr(s0, .5), d80=m71.thr(s0, .8), s0=s0[0], s15=s0[15], s24=s0[24], d80_lam25=m71.thr(s25, .8)))
    T = pd.DataFrame(rows)
    # (c) değişim denetimleri, 25 sistem
    a, b = m77.kes(data, 2015).loc[S25], m77.kes(data, 2025).loc[S25]
    hc = ("change", "ortak25", S25, 2025)
    vc = m77.veri(hc, data)
    com, F = m77.degisim(a, b, [0.0, .25])
    S75, es = m77.paylar(hc, vc, tam=True)
    assert com == S25
    DG = []
    for k in m77.KEYS:
        s0, s25 = F[k][0].mean(axis=0), F[k][1].mean(axis=0)
        assert np.abs(s0 - S75[k]).max() < 1e-9 and (m71.thr(s0, .5), m71.thr(s0, .8)) == tuple(es[k]), k                            # Kapı 2
        DG.append(dict(set="ortak25", audit=k, cycle=2025, n=len(S25), d50=m71.thr(s0, .5), d80=m71.thr(s0, .8), s0=s0[0], s15=s0[15], s24=s0[24], d80_lam25=m71.thr(s25, .8)))
    DG = pd.DataFrame(DG).set_index("audit", drop=False)
    nl = len(H)
    S47 = [i for i in m77.kes(data, 2025).index if i in var[2015]]
    assert len(S47) == 47
    ek = [hc, ("level", "ortak25", S25, 2025), ("change", "ortak47", S47, 2025), ("level", "ortak47", S47, 2025)]                    # (d): son üçü yalnız eşlemeli fark için
    H, V = [*H, *ek], [*V, vc, *(m77.veri(h, data) for h in ek[1:])]
    print(f"kapı 1 ve 2 geçti ({time.time() - t0:.0f} s)", flush=True)

    # ---- yeniden örnekleme: eşikler (betik 75) ve hatalar; aynı kümenin döngüleri aynı çekilişleri paylaşır
    adim = 50
    isler = [(hi, h, v, b, min(b + adim, a_.B)) for hi, (h, v) in enumerate(zip(H, V)) for b in range(0, a_.B, adim)]
    top: dict = {}
    with ProcessPoolExecutor(a_.isci) as ex:
        for hi, out in ex.map(is_parcasi, isler, chunksize=1):
            for k, b, x, y in out:
                top.setdefault((hi, k), []).append((b, x, y))
    pc = lambda x: np.percentile(x, [2.5, 97.5], method="nearest")  # noqa: E731
    e = {}
    d80 = {}
    for (hi, k), L in sorted(top.items()):
        L = np.array(sorted(L))
        assert np.array_equal(L[:, 0], np.arange(a_.B))
        d80[(H[hi][1], k if k != "level" else f"level{H[hi][3]}")] = L[:, 2]
        if hi > nl:
            continue
        if hi == nl:
            for c, x in (("d50", L[:, 1]), ("d80", L[:, 2])):
                DG.loc[k, f"{c}_lo"], DG.loc[k, f"{c}_hi"] = pc(x)
            continue
        n = len(V[hi][0])
        ix = np.array([np.random.default_rng([m71.SEED, 77, n, b]).integers(0, n, n) for b in range(a_.B)])      # m77.parti ile aynı tohum
        e[hi] = hata(V[hi][0][ix], V[hi][1][ix])
        for c, x in (("d50", L[:, 1]), ("d80", L[:, 2]), ("rmse_core", e[hi])):
            T.loc[hi, f"{c}_lo"], T.loc[hi, f"{c}_hi"] = pc(x)
        T.loc[hi, "share_slope_not_positive"] = float(np.isinf(e[hi]).mean())
    oran = {}
    for ad, ys in (("ortak19", ESIT_PC), ("ortak38", (2015, 2025))):
        i22, ie = next(i for i, h in enumerate(H[:nl]) if h[1] == ad and h[3] == 2022), [i for i, h in enumerate(H[:nl]) if h[1] == ad and h[3] in ys]
        assert all(np.isfinite(e[i]).all() for i in ie), ad                                                # problem çözme döngülerinde eğim her çekilişte artı
        q = e[i22] / np.mean([e[i] for i in ie], axis=0)
        oran[ad] = {"error_2022_over_mean_of": list(ys), "ratio": float(T.rmse_core[i22] / T.rmse_core[ie].mean()), "lo95": float(pc(q)[0]), "hi95": float(pc(q)[1])}
    # (d) eşlemeli fark: değişim - düzey 2025
    RT = pd.read_csv(OUT / "al_refset_thresholds.csv").set_index(["set", "audit", "cycle", "lam"]).sort_index()
    nokta = lambda ad, k: float(DG.d80[k]) if (ad, k != "level") == ("ortak25", True) else float(RT.loc[(ad, k, 2025, 0.0)].d80)  # noqa: E731
    P = []
    for ad in ("ortak25", "ortak47"):
        y = d80[(ad, "level2025")]
        assert tuple(pc(y)) == tuple(RT.loc[(ad, "level", 2025, 0.0)][["d80_lo", "d80_hi"]]), ad                                       # Kapı 3: betik 77 ile aynı çekilişler
        for k in m77.KEYS:
            with np.errstate(invalid="ignore"):
                f = d80[(ad, k)] - y
            bel = np.isnan(f)                                                         # iki eşik de 150'nin ötesinde
            P.append(dict(set=ad, audit=k, d80_change=nokta(ad, k), d80_level=nokta(ad, "level"), diff=nokta(ad, k) - nokta(ad, "level"), lo95=pc(f[~bel])[0], hi95=pc(f[~bel])[1],
                          share_positive=float((f[~bel] > 0).mean()), n_undefined=int(bel.sum())))
    m71.write(pd.DataFrame(P), "al_same_systems_paired.csv")
    m71.write(T, "al_same_systems.csv")
    m71.write(DG.reset_index(drop=True), "al_same_systems_change.csv")
    (OUT / "al_same_systems.json").write_text(json.dumps(
        {"seed": m71.SEED, "B": a_.B, "alpha": m71.ALPHA, "betik_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), "durum": "sonradan; önceden yazılmış plan yok",
         "ortak19": S19, "oran": oran, "sure_s": round(time.time() - t0)}, ensure_ascii=False, indent=1), encoding="utf-8")
    pd.set_option("display.width", 250, "display.max_columns", 40)
    print(T.round(3).to_string(index=False))
    print(DG.round(3).to_string(index=False))
    print(pd.DataFrame(P).round(3).to_string(index=False))
    print(json.dumps(oran, indent=1), S19, f"süre {time.time() - t0:.0f} s", sep="\n")


if __name__ == "__main__":
    main()
