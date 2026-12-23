# -*- coding: utf-8 -*-
"""
75_m1_threshold_bootstrap.py — Makale 1: Δ50 ve Δ80 için tam yeniden örnekleme aralığı.

Ön-belirleme: analysis/ONBELIRLEME_DENETIM_SINIRLARI_2026-12-23.md, blok G (bu betikten önce yazıldı).
Betik 71'in aralığı yalnız denetlenen sistemleri örnekler, başvuru kümesini sabit tutar. Burada her örneklemde bütün
regresyonlar yeniden uydurulur; eşiği belirleyen artık yayılımının belirsizliği de aralığa girer. λ = 0.
Kapı: çekilişsiz koşu, al_injection.csv'deki bütün Δ paylarını birebir üretmeli; üretmezse betik durur.
Tohum göreve bağlıdır ([SEED, hücre, örneklem]); sonuç işçi sayısından bağımsızdır.
Girdi: betik 71'in load() verisi, data/derived/audit_limits/{al_injection.csv, al_thresholds.csv}
Çıktı: data/derived/audit_limits/{al_threshold_boot.csv, al_threshold_boot.json}
Kullanım: python -I -X utf8 analysis/75_m1_threshold_bootstrap.py [--B 2000] [--isci 8]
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

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "derived" / "audit_limits"
SEED, ALPHA = 20261223, 0.10
DEL = np.arange(0, 151).astype(float)
BLOK = [DEL[i:i + 25] for i in range(0, 151, 25)]                  # Δ blok blok taranır; %80'e ulaşan eğride durulur (bellek ve süre)
CELLS = [("all", "linear"), ("all", "quadratic"), ("oecd", "linear"), ("oecd", "quadratic")]
CYCLES = [2003, 2012, 2015, 2022, 2025]


def m71():
    s = importlib.util.spec_from_file_location("m71", ROOT / "analysis" / "71_m1_audit_limits.py")
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def design(c, spec):
    z = (c - 470.0) / 100.0
    return np.stack([np.ones_like(z), z] + ([z * z] if spec == "quadratic" else []), axis=-1)


def refit(X, y, X1, y1):
    """i. satır (X[i], y[i]) yerine (X1[i, k], y1[i, k]) konunca katsayılar: (m, K, p). m = len(X1)."""
    m = len(X1)
    A = (X.T @ X)[None, None] - np.einsum("ip,iq->ipq", X[:m], X[:m])[:, None] + np.einsum("ikp,ikq->ikpq", X1, X1)
    g = (X.T @ y)[None, None] - (X[:m] * y[:m, None])[:, None] + X1 * y1[..., None]
    return A, g


def rank_flag(V, own, n):
    """V[i, k, j] < own[i, k] sayısı; V[i, k, i] own'a eşitlenmiş olmalı."""
    return ((V < own[..., None]).sum(-1) + 1) / n <= ALPHA + 1e-12


def level_share(c, y, spec, dl, _):
    n = len(c)
    X, X1 = design(c, spec), design(c[:, None] + dl, spec)
    y1 = np.broadcast_to(y[:, None], (n, len(dl)))
    A, g = refit(X, y, X1, y1)
    b = np.linalg.solve(A, g[..., None])[..., 0]
    R = y - b @ X.T
    own = y1 - (X1 * b).sum(-1)
    i = np.arange(n)
    R[i, :, i] = own
    return {"level": rank_flag(R, own, n).mean(0)}


def change_share(c25, y25, c15, y15, spec, dl, biten):
    """İlk m = len(c15) satır iki döngüde de bulunan sistemlerdir; aynı sıradadır. biten: artık hesaplanmayacak ölçüler."""
    m, n = len(c15), len(c25)
    i = np.arange(m)
    Xa = design(c15, spec)
    ba = np.linalg.lstsq(Xa, y15, rcond=None)[0]
    a15 = y15 - Xa @ ba
    s15 = a15 / np.sqrt((a15 @ a15) / (m - Xa.shape[1]))
    X, X1 = design(c25, spec), design(c25[:m, None] + dl, spec)
    y1 = np.broadcast_to(y25[:m, None], (m, len(dl)))
    A, g = refit(X, y25, X1, y1)
    b = np.linalg.solve(A, g[..., None])[..., 0]
    R = y25 - b @ X.T
    R[i, :, i] = y1 - (X1 * b).sum(-1)
    rm = np.sqrt((R ** 2).sum(-1) / (n - X.shape[1]))
    dC = c25[:m] - c15
    Z = np.column_stack([np.ones(m), dC / 10.0, (c15 - 470.0) / 100.0])
    Z1 = np.stack(np.broadcast_arrays(1.0, (dC[:, None] + dl) / 10.0, ((c15 - 470.0) / 100.0)[:, None]), axis=-1)
    A2 = (Z.T @ Z)[None, None] - np.einsum("ip,iq->ipq", Z, Z)[:, None] + np.einsum("ikp,ikq->ikpq", Z1, Z1)
    Ai = np.linalg.inv(A2)
    H = np.einsum("jp,ikpq,jq->ikj", Z, Ai, Z, optimize=True)
    H[i, :, i] = np.einsum("ikp,ikpq,ikq->ik", Z1, Ai, Z1, optimize=True)
    out = {}
    for ad in ("pts", "rmse"):
        if {f"uncond_{ad}", f"cond_press_{ad}", f"cond_stud_{ad}"} <= biten: continue
        V = R[:, :, :m] - a15 if ad == "pts" else R[:, :, :m] / rm[..., None] - s15
        own = V[i, :, i]
        out["uncond_" + ad] = rank_flag(V, own, m).mean(0)
        g2 = V @ Z - own[..., None] * Z[:, None] + own[..., None] * Z1
        b2 = np.einsum("ikpq,ikq->ikp", Ai, g2)
        Q = V - b2 @ Z.T
        Q[i, :, i] = own - (Z1 * b2).sum(-1)
        P = Q / (1 - H)
        out["cond_press_" + ad] = rank_flag(P, P[i, :, i], m).mean(0)
        s2 = ((Q ** 2).sum(-1)[..., None] - Q ** 2 / (1 - H)) / (m - Z.shape[1] - 1)
        S = Q / np.sqrt(s2 * (1 - H))
        out["cond_stud_" + ad] = rank_flag(S, S[i, :, i], m).mean(0)
    return out


def tara(fonk, tam=False):
    """fonk(dl, biten) -> {ölçü: pay}. tam: bütün ızgaranın payları; değilse {ölçü: [Δ50, Δ80]}."""
    pay, es = {}, {}
    for dl in BLOK:
        for k, s in fonk(dl, set() if tam else {k for k, e in es.items() if np.isfinite(e[1])}).items():
            pay.setdefault(k, []).append(s)
            e = es.setdefault(k, [np.inf, np.inf])
            for j, q in enumerate((.5, .8)):
                w = np.flatnonzero(s >= q - 1e-12)
                if len(w) and not np.isfinite(e[j]): e[j] = float(dl[w[0]])
        if not tam and all(np.isfinite(e[1]) for e in es.values()): break
    return ({k: np.concatenate(v) for k, v in pay.items()}, es) if tam else es


def hucre_verisi(data, h):
    tur, cy, sc, sp = h
    al = lambda y: data[y][(data[y].scope == sc) & (data[y].spec == sp)].set_index("iso3")  # noqa: E731
    if tur == "level":
        g = al(cy)
        return g.core.to_numpy(float), g.dom.to_numpy(float)
    a, b = al(2015), al(2025)
    com = [k for k in b.index if k in a.index]
    assert len(com) == len(a), "2015'teki her sistem 2025'te de olmalı (tek katmanlı 2015 uydurması bu varsayıma dayanır)"
    b = b.loc[com + [k for k in b.index if k not in a.index]]
    a = a.loc[com]
    return tuple(x.to_numpy(float) for x in (b.core, b.dom, a.core, a.dom))


def paylar(h, v, ix=None, tam=False):
    if ix is not None:
        v = (v[0][ix], v[1][ix]) + tuple(x[ix[:len(v[2])]] for x in v[2:])
    f = level_share if h[0] == "level" else change_share
    return tara(lambda dl, biten: f(*v, h[3], dl, biten), tam)


def parti(arg):
    """Bir hücrenin b0..b1 örneklemleri: [(ölçü, b, d50, d80)]"""
    hi, h, v, b0, b1 = arg
    out = []
    for b in range(b0, b1):
        rng = np.random.default_rng([SEED, hi, b])
        if h[0] == "level":
            ix = rng.integers(0, len(v[0]), len(v[0]))
        else:
            m, n = len(v[2]), len(v[0])
            ix = np.concatenate([rng.integers(0, m, m), rng.integers(m, n, n - m)])
        out += [(k, b, *e) for k, e in paylar(h, v, ix).items()]
    return hi, out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--B", type=int, default=2000)
    ap.add_argument("--isci", type=int, default=8)
    a = ap.parse_args()
    t0 = time.time()
    data = m71().load()
    H = [("level", y, sc, sp) for y in CYCLES for sc, sp in CELLS] + [("change", 2025, sc, sp) for sc, sp in CELLS]
    V = [hucre_verisi(data, h) for h in H]
    inj = pd.read_csv(OUT / "al_injection.csv")
    inj = inj[inj.lam == 0]
    nokta, n_kapi = {}, 0
    for h, v in zip(H, V):                                                            # KAPI
        S, es = paylar(h, v, tam=True)
        for k, s in S.items():
            e = inj[(inj.audit == k) & (inj.cycle == h[1]) & (inj.scope == h[2]) & (inj.spec == h[3])].sort_values("delta")
            assert len(e) == len(DEL) and np.array_equal(e.delta.to_numpy(float), DEL), (h, k, len(e))
            fark = np.abs(e.share.to_numpy(float) - s)
            assert fark.max() < 1e-5, (h, k, "Δ =", DEL[fark.argmax()], "71:", e.share.to_numpy()[fark.argmax()], "75:", s[fark.argmax()])
            nokta[(h, k)] = tuple(es[k])
            n_kapi += len(DEL)
    print(f"kapı geçti: {len(nokta)} eğri, {n_kapi} pay betik 71 ile aynı ({time.time() - t0:.0f} s)", flush=True)
    adim = 50
    isler = [(hi, h, v, b, min(b + adim, a.B)) for hi, (h, v) in enumerate(zip(H, V)) for b in range(0, a.B, adim)]
    top: dict = {}
    with ProcessPoolExecutor(a.isci) as ex:
        for hi, out in ex.map(parti, isler, chunksize=1):
            for k, b, x, y in out:
                top.setdefault((H[hi], k), []).append((b, x, y))
    esk = pd.read_csv(OUT / "al_thresholds.csv")
    sat = []
    for (h, k), L in top.items():
        L = np.array(sorted(L))
        assert len(L) == a.B and np.array_equal(L[:, 0], np.arange(a.B))
        d50, d80 = nokta[(h, k)]
        o = esk[(esk.audit == k) & (esk.cycle == h[1]) & (esk.scope == h[2]) & (esk.spec == h[3]) & (esk.lam == 0)].iloc[0]
        assert (o.d50, o.d80) == (d50, d80), (h, k, o.d50, o.d80, d50, d80)
        p = lambda x: np.percentile(x, [2.5, 97.5], method="nearest")  # noqa: E731
        (a1, a2), (b1, b2) = p(L[:, 1]), p(L[:, 2])
        sat.append(dict(audit=k, cycle=h[1], scope=h[2], spec=h[3], lam=0.0, n=int(o.n), d50=d50, d50_lo=a1, d50_hi=a2, d80=d80, d80_lo=b1, d80_hi=b2,
                        d80_boot_median=float(np.median(L[:, 2])), share_d80_not_reached=float(np.isinf(L[:, 2]).mean()), d80_lo_fixed=o.d80_lo, d80_hi_fixed=o.d80_hi))
    T = pd.DataFrame(sat)
    t = OUT / "al_threshold_boot.tmp"
    T.to_csv(t, index=False, encoding="utf-8")
    os.replace(t, OUT / "al_threshold_boot.csv")
    sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()  # noqa: E731
    (OUT / "al_threshold_boot.json").write_text(json.dumps(
        {"seed": SEED, "B": a.B, "alpha": ALPHA, "lam": 0, "betik_sha256": sha(Path(__file__)), "al_injection_sha256": sha(OUT / "al_injection.csv"),
         "onbelirleme_sha256": sha(ROOT / "analysis" / "ONBELIRLEME_DENETIM_SINIRLARI_2026-12-23.md"),
         "kapi": f"{len(nokta)} eğri, {n_kapi} pay betik 71 ile aynı", "sure_s": round(time.time() - t0)}, ensure_ascii=False, indent=1), encoding="utf-8")
    pd.set_option("display.width", 250, "display.max_columns", 40, "display.max_rows", 200)
    print(T.round(3).to_string(index=False))
    print(f"süre {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
