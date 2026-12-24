# -*- coding: utf-8 -*-
"""
77_m1_reference_sets.py — Makale 1: sabit başvuru kümesinde eşikler, eşik kuralı, gerçek kazanç senaryoları (H) ve tekrarlanan alan kıyası (I).

Ön-belirleme: analysis/ONBELIRLEME_BASVURU_KUMESI_2026-12-23.md (bu betikten önce yazıldı).
Yeni enjeksiyon kodu yok: nokta tahminleri betik 71'in, yeniden örnekleme betik 75'in işlevleriyle; burada yalnız kümeler değişir.
Kapılar: (1) çekilişsiz betik 75 eğrileri, aynı kümede betik 71'in eğrileriyle birebir; (2) bütün katılımcılarla kural hücrelerinin
Δ80'i al_thresholds.csv ile aynı; (3) sabit kümede RMSE'ler al_fixed_set.csv ile aynı; (4) koşullu denetim = ΔI regresyonu (I3).
Girdi: betik 71 load(); data/derived/audit_limits/{al_thresholds.csv, al_fixed_set.csv}; data/derived/pisa_scores_wide.csv (I bloğu)
Çıktı: data/derived/audit_limits/{al_refset_thresholds.csv, al_refset_injection.csv, al_rule_check.csv, al_gain_scenarios.csv,
       al_refset_turkiye.csv, al_benchmark.csv,
       al_transfer_rate.csv, al_refset_paired.csv, al_refset_boot.json}
Kullanım: python -I -X utf8 analysis/77_m1_reference_sets.py [--B 10000] [--isci 8]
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
from scipy import stats

HERE = Path(__file__).resolve().parent
PRE = HERE / "ONBELIRLEME_BASVURU_KUMESI_2026-12-23.md"
Z10, Z80 = -stats.norm.ppf(0.10), stats.norm.ppf(0.80)
G_GRID = [0.0, -0.1, -0.2, -0.3]
KEYS = ["uncond_pts", "uncond_rmse", "cond_press_pts", "cond_press_rmse"]


def modul(ad: str, dosya: str):
    s = importlib.util.spec_from_file_location(ad, HERE / dosya)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


m71, m75 = modul("m71", "71_m1_audit_limits.py"), modul("m75", "75_m1_threshold_bootstrap.py")
OUT = m71.OUT


def kes(data, y, sc="all"):
    return data[y][(data[y].scope == sc) & (data[y].spec == "linear")].set_index("iso3")


def uydur(g):
    """(artık, RMSE, eğim) — yalnız g'nin sistemleriyle."""
    r, rm, sl, _ = m71.fit(g.core.to_numpy(float), g.dom.to_numpy(float), "linear")
    return pd.Series(r, index=g.index), rm, float(sl[0])


def egriler(lams, f, *a):
    esk, m71.LAMS = m71.LAMS, list(lams)
    try:
        return f(*a)
    finally:
        m71.LAMS = esk


def degisim(a, b, lams):
    """2015 (a) ve 2025 (b) kesitleriyle betik 71'in değişim enjeksiyonu; a'nın artıkları a'nın kendi hattından."""
    r, rm, _ = uydur(a)
    com, F = egriler(lams, m71.inject_change, b, r, r / rm, a.core, "linear")
    return com, {k: F[k] for k in KEYS}


def kural(sigma, s):
    return Z10 * sigma / s, (Z10 + Z80) * sigma / s


def degisim_istatistikleri(a, b):
    """Enjeksiyonsuz: koşulsuz ve koşullu istatistikler (puan, RMSE), b eğimi ve γ."""
    ra, rma, _ = uydur(a)
    rb, rmb, sl = uydur(b)
    com = [i for i in b.index if i in a.index]
    dp = (rb.loc[com] - ra.loc[com]).to_numpy(float)
    ds = (rb.loc[com] / rmb - ra.loc[com] / rma).to_numpy(float)
    dC, c0 = (b.core.loc[com] - a.core.loc[com]).to_numpy(float), a.core.loc[com].to_numpy(float)
    X = np.column_stack([np.ones(len(com)), dC / 10.0, (c0 - 470.0) / 100.0])
    ep, es = m71.press_stud(X, dp)[0], m71.press_stud(X, ds)[0]
    gam = float(np.linalg.lstsq(X, dp, rcond=None)[0][1] / 10.0)
    return com, {"uncond_pts": dp, "uncond_rmse": ds, "cond_press_pts": ep, "cond_press_rmse": es}, sl, gam


# ----------------------------------------------------------------------------- yeniden örnekleme
def kiyas_kesiti(d, y, S):
    """I bloğu: d denetim alanı, çekirdek öteki iki alanın ortalaması."""
    w = pd.read_csv(m71.D / "pisa_scores_wide.csv", encoding="utf-8-sig")
    w = w[w.cycle == y].set_index("iso3").loc[S]
    o = [k for k in ("math", "reading", "science") if k != d]
    return pd.DataFrame({"core": w[[f"{k}_mean" for k in o]].mean(axis=1, skipna=False), "dom": w[f"{d}_mean"]})


def veri(h, data):
    tur, ad, S, y = h
    if ad.startswith("kiyas_"):
        a, b = (kiyas_kesiti(ad[6:], q, S) for q in (2015, 2025))
        v = tuple(x.to_numpy(float) for x in ((b.core, b.dom) if tur == "level" else (b.core, b.dom, a.core, a.dom)))
        assert all(np.isfinite(x).all() for x in v), ad
        return v
    if tur == "level":
        g = kes(data, y).loc[S]
        return g.core.to_numpy(float), g.dom.to_numpy(float)
    sc = "oecd" if ad == "OECD35" else "all"
    a, b = kes(data, 2015, sc).loc[S], kes(data, 2025, sc).loc[S]
    return tuple(x.to_numpy(float) for x in (b.core, b.dom, a.core, a.dom))


def paylar(h, v, ix=None, tam=False):
    if ix is not None:
        v = tuple(x[ix] for x in v)
    f = m75.level_share if h[0] == "level" else m75.change_share
    return m75.tara(lambda dl, biten: f(*v, "linear", dl, biten), tam)


def parti(arg):
    hi, h, v, b0, b1 = arg
    out = []
    for b in range(b0, b1):
        rng = np.random.default_rng([m71.SEED, 77, len(v[0]), b])                   # aynı küme = aynı çekiliş (I4 eşlemesi)
        ix = rng.integers(0, len(v[0]), len(v[0]))
        out += [(k, b, *e) for k, e in paylar(h, v, ix).items() if k == "level" or k in KEYS]
    return hi, out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--B", type=int, default=10000)
    ap.add_argument("--isci", type=int, default=8)
    a_ = ap.parse_args()
    t0 = time.time()
    data = m71.load()
    esk = pd.read_csv(OUT / "al_thresholds.csv")
    sabit = pd.read_csv(OUT / "al_fixed_set.csv").set_index(["set", "cycle"])
    dort = (2003, 2012, 2015, 2025)
    S25 = [i for i in kes(data, 2025).index if all(i in kes(data, y).index for y in dort)]
    S47 = [i for i in kes(data, 2025).index if i in kes(data, 2015).index]
    S35 = [i for i in kes(data, 2025, "oecd").index if i in kes(data, 2015, "oecd").index]
    assert (len(S25), len(S47), len(S35)) == (25, 47, 35), (len(S25), len(S47), len(S35))
    H = [("level", "ortak25", S25, y) for y in dort] + [("level", "ortak47", S47, y) for y in (2015, 2025)] \
        + [("change", "ortak47", S47, 2025), ("change", "OECD35", S35, 2025)] \
        + [(t, "kiyas_" + d, S47, 2025) for d in ("math", "reading", "science") for t in ("level", "change")]
    V = [veri(h, data) for h in H]

    # ---- H1, H2: nokta tahminleri (betik 71) ve kapı 1
    thr, inj, nokta = [], [], {}
    for h, v in zip(H, V):
        tur, ad, S, y = h
        if tur == "level":
            g = kiyas_kesiti(ad[6:], y, S) if ad.startswith("kiyas_") else kes(data, y).loc[S]
            _, rm, sl = uydur(g)
            if ad.startswith("ortak"):
                k = sabit.loc[("25_dort_dongu" if ad == "ortak25" else "47_2015_2025", y)]
                assert abs(k.rmse - rm) < 1e-6 and abs(k.slope - sl) < 1e-9, (ad, y)                    # Kapı 3
            F = {"level": egriler([0.0, .25], m71.inject_level, v[0], v[1], "linear", 1.0)}
        else:
            sc = "oecd" if ad == "OECD35" else "all"
            a, b = (kiyas_kesiti(ad[6:], q, S) if ad.startswith("kiyas_") else kes(data, q, sc).loc[S] for q in (2015, 2025))
            _, rm, sl = uydur(b)
            com, F = degisim(a, b, [0.0, .25])
            assert com == S
        S75, es = paylar(h, v, tam=True)
        for k, f in F.items():
            sh = f[0].mean(axis=0)
            assert np.abs(sh - S75[k]).max() < 1e-9, (h[:2], y, k)                                       # Kapı 1
            nokta[(h[1], h[0], y, k)] = tuple(es[k])
            for q, lam in enumerate((0.0, .25)):
                s = f[q].mean(axis=0)
                thr.append(dict(set=ad, audit=k, cycle=y, n=len(S), lam=lam, rmse=rm, slope=sl, rmse_core=rm / sl, d50=m71.thr(s, .5),
                                d80=m71.thr(s, .8), s0=s[0], s15=s[15], s24=s[24]))
                inj += [dict(set=ad, audit=k, cycle=y, lam=lam, delta=int(d), share=round(float(s[j]), 6)) for j, d in enumerate(m71.DELTAS)]
    print(f"kapı 1 ve 3 geçti ({time.time() - t0:.0f} s)", flush=True)

    # ---- H4: eşik kuralı
    rul = []
    for ad, sc, ys in (("hepsi", "all", m71.CYCLES), ("OECD", "oecd", m71.CYCLES), ("ortak25", "all", dort), ("ortak47", "all", (2015, 2025))):
        for y in ys:
            g = kes(data, y, sc)
            g = g.loc[S25] if ad == "ortak25" else g.loc[S47] if ad == "ortak47" else g
            r, rm, sl = uydur(g)
            if ad in ("hepsi", "OECD"):
                o = esk[(esk.audit == "level") & (esk.cycle == y) & (esk.scope == sc) & (esk.spec == "linear") & (esk.lam == 0)].iloc[0]
                d50, d80 = o.d50, o.d80
            else:
                o = next(t for t in thr if (t["set"], t["audit"], t["cycle"], t["lam"]) == (ad, "level", y, 0.0))
                d50, d80 = o["d50"], o["d80"]
            sd = float(r.std(ddof=1))
            k50, k80 = kural(sd, sl)
            rul.append(dict(set=ad, audit="level", cycle=y, n=len(g), sigma=sd, signal=sl, rule_d50=k50, d50=d50, rule_d80=k80, d80=d80))
    for ad, sc, tek in (("hepsi", "all", False), ("OECD", "oecd", False), ("ortak47", "all", True), ("OECD35", "oecd", True)):
        a, b = kes(data, 2015, sc), kes(data, 2025, sc)
        b = b.loc[[i for i in b.index if i in a.index]] if tek else b
        com, st, sl, gam = degisim_istatistikleri(a, b)
        for k, s in (("uncond_pts", sl), ("cond_press_pts", sl + gam)):
            if tek:
                o = next(t for t in thr if (t["set"], t["audit"], t["lam"]) == (ad, k, 0.0))
                d50, d80 = o["d50"], o["d80"]
            else:
                o = esk[(esk.audit == k) & (esk.scope == sc) & (esk.spec == "linear") & (esk.lam == 0)].iloc[0]
                d50, d80 = o.d50, o.d80
                _, F = degisim(a, b, [0.0])                                                              # Kapı 2
                assert m71.thr(F[k][0].mean(axis=0), .8) == d80, (ad, k)
            sd = float(np.std(st[k], ddof=1))
            k50, k80 = kural(sd, s)
            rul.append(dict(set=ad, audit=k, cycle=2025, n=len(com), sigma=sd, signal=s, gamma=gam, rule_d50=k50, d50=d50, rule_d80=k80, d80=d80))
    R = pd.DataFrame(rul)
    R["ratio_d50"], R["ratio_d80"], R["d80_over_sd"] = R.d50 / R.rule_d50, R.d80 / R.rule_d80, R.d80 * R.signal / R.sigma
    m71.write(R, "al_rule_check.csv")

    # ---- H5: gerçek kazanç senaryoları
    sen = []
    for ad, sc, tek in (("hepsi", "all", False), ("ortak47", "all", True), ("OECD35", "oecd", True)):
        a, b = kes(data, 2015, sc), kes(data, 2025, sc)
        b = b.loc[[i for i in b.index if i in a.index]] if tek else b
        _, _, sl = uydur(b)
        _, F = degisim(a, b, [sl + g for g in G_GRID])
        for k, f in F.items():
            for q, g in enumerate(G_GRID):
                s = f[q].mean(axis=0)
                sen.append(dict(set=ad, audit=k, g=g, tau=sl + g, n=f.shape[1], **{f"s{d}": float(s[d]) for d in (0, 10, 15, 20, 24, 30, 40, 50, 60)}))
    m71.write(pd.DataFrame(sen), "al_gain_scenarios.csv")

    # ---- H6: Türkiye
    tur = []
    for ad, sc in (("ortak47", "all"), ("OECD35", "oecd")):
        S = S47 if ad == "ortak47" else S35
        com, st, sl, gam = degisim_istatistikleri(kes(data, 2015, sc).loc[S], kes(data, 2025, sc).loc[S])
        i = com.index("TUR")
        for k, v in st.items():
            tur.append(dict(set=ad, audit=k, n=len(com), value=float(v[i]), rank_low=int((v < v[i]).sum()) + 1, p=(int((v < v[i]).sum()) + 1) / len(com), gamma=gam))
    m71.write(pd.DataFrame(tur), "al_refset_turkiye.csv")
    # ---- I: tekrarlanan alan kıyası
    kiy = []
    for ad in ("ortak47", "kiyas_math", "kiyas_reading", "kiyas_science"):
        a, b = (kiyas_kesiti(ad[6:], q, S47) if ad.startswith("kiyas_") else kes(data, q).loc[S47] for q in (2015, 2025))
        (ra, _, sa), (rb, _, sb) = uydur(a), uydur(b)
        com, st, sl, gam = degisim_istatistikleri(a, b)
        s0, s1 = float(ra.std(ddof=1)), float(rb.std(ddof=1))
        rho = float(np.corrcoef(ra.to_numpy(), rb.loc[ra.index].to_numpy())[0, 1])
        d = {t["audit"]: t for t in thr if t["set"] == ad and t["lam"] == 0.0 and t["cycle"] == 2025}
        hedef = 24 * (sl + gam) / (Z10 + Z80)                                    # koşullu Δ80 = 24 için gereken σ
        kiy.append(dict(audit_domain="innovative" if ad == "ortak47" else ad[6:], n=len(com), sd15=s0, sd25=s1, slope15=sa, slope25=sb, rho=rho,
                        sd_change=float(np.std(st["uncond_pts"], ddof=1)), sd_press=float(np.std(st["cond_press_pts"], ddof=1)), gamma=gam,
                        d80_level25=d["level"]["d80"], d80_uncond=d["uncond_pts"]["d80"], d80_cond=d["cond_press_pts"]["d80"],
                        s24_uncond=d["uncond_pts"]["s24"], s24_cond=d["cond_press_pts"]["s24"],
                        sigma_needed=hedef, rho_needed=(s0 ** 2 + s1 ** 2 - hedef ** 2) / (2 * s0 * s1)))
    m71.write(pd.DataFrame(kiy), "al_benchmark.csv")
    # ---- I3: aktarım oranı ve kapı 4
    akt = []
    for ad, sc, S in (("ortak47", "all", S47), ("ortak47_TURsuz", "all", [i for i in S47 if i != "TUR"]), ("OECD35", "oecd", S35)):
        a, b = kes(data, 2015, sc).loc[S], kes(data, 2025, sc).loc[S]
        dI, dC, c0 = (x.to_numpy(float) for x in (b.dom - a.dom, b.core - a.core, a.core))
        X = np.column_stack([np.ones(len(S)), dC, (c0 - 470.0) / 100.0])
        com, st, sl, gam = degisim_istatistikleri(a, b)
        assert com == list(S) and np.abs(m71.press_stud(X, dI)[0] - st["cond_press_pts"]).max() < 1e-8, ad      # Kapı 4
        XtXi = np.linalg.inv(X.T @ X)
        be = XtXi @ X.T @ dI
        r, h = dI - X @ be, np.einsum("ij,jk,ik->i", X, XtXi, X)
        se = float(np.sqrt((XtXi @ (X.T * (r / (1 - h)) ** 2) @ X @ XtXi)[1, 1]))
        q = stats.t.ppf(.975, len(S) - 3)
        assert abs(be[1] - (sl + gam)) < 1e-9, ad
        akt.append(dict(set=ad, n=len(S), tau=float(be[1]), se_hc3=se, lo95=float(be[1] - q * se), hi95=float(be[1] + q * se), slope25=sl))
    m71.write(pd.DataFrame(akt), "al_transfer_rate.csv")
    print(f"H4–H6 ve I bitti ({time.time() - t0:.0f} s)", flush=True)

    # ---- H3: yeniden örnekleme
    adim = 50
    isler = [(hi, h, v, b, min(b + adim, a_.B)) for hi, (h, v) in enumerate(zip(H, V)) for b in range(0, a_.B, adim)]
    top: dict = {}
    with ProcessPoolExecutor(a_.isci) as ex:
        for hi, out in ex.map(parti, isler, chunksize=1):
            for k, b, x, y in out:
                top.setdefault((hi, k), []).append((b, x, y))
    T = pd.DataFrame(thr)
    for c in ("d50_lo", "d50_hi", "d80_lo", "d80_hi", "share_d80_not_reached"):
        T[c] = np.nan
    pc = lambda x: np.percentile(x, [2.5, 97.5], method="nearest")  # noqa: E731
    for (hi, k), L in top.items():
        L = np.array(sorted(L))
        assert len(L) == a_.B and np.array_equal(L[:, 0], np.arange(a_.B))
        _, ad, _, y = H[hi]
        w = (T.set == ad) & (T.audit == k) & (T.cycle == y) & (T.lam == 0)
        assert w.sum() == 1 and (T.loc[w, "d50"].iloc[0], T.loc[w, "d80"].iloc[0]) == nokta[(ad, H[hi][0], y, k)], (ad, k, y)
        T.loc[w, ["d50_lo", "d50_hi"]], T.loc[w, ["d80_lo", "d80_hi"]] = pc(L[:, 1]), pc(L[:, 2])
        T.loc[w, "share_d80_not_reached"] = float(np.isinf(L[:, 2]).mean())
    # ---- I4: eşlemeli farklar
    dizi = {}
    for (hi, k), L in top.items():
        dizi[(H[hi][1], H[hi][0], H[hi][3], k)] = np.array(sorted(L))[:, 2]
    esl = []
    N = lambda ad, tur, y, k: nokta[(ad, tur, y, k)][1]  # noqa: E731
    def fark(ad, x, y, nx, ny):
        with np.errstate(invalid="ignore"):
            f = x - y
        belirsiz = np.isnan(f)                                                   # iki eşik de 150'nin ötesinde
        lo, hi_ = pc(np.sort(f[~belirsiz]))
        esl.append(dict(comparison=ad, d80_a=nx, d80_b=ny, diff=nx - ny, lo95=lo, hi95=hi_, share_positive=float((f[~belirsiz] > 0).mean()), n_undefined=int(belirsiz.sum())))
    eq = [("ortak25", "level", y, "level") for y in (2003, 2015, 2025)]
    fark("2012 - ort(2003, 2015, 2025), 25 sistem", dizi[("ortak25", "level", 2012, "level")], np.mean([dizi[q] for q in eq], axis=0),
         N("ortak25", "level", 2012, "level"), float(np.mean([N(*q) for q in eq])))
    yk = ("ortak47", "change", 2025, "cond_press_pts")
    ky = [("kiyas_" + d, "change", 2025, "cond_press_pts") for d in ("math", "reading", "science")]
    for q in ky:
        fark(f"yenilikçi - {q[0]}, koşullu, puan", dizi[yk], dizi[q], N(*yk), N(*q))
    fark("yenilikçi - ort(üç alan), koşullu, puan", dizi[yk], np.mean([dizi[q] for q in ky], axis=0), N(*yk), float(np.mean([N(*q) for q in ky])))
    m71.write(pd.DataFrame(esl), "al_refset_paired.csv")
    m71.write(T, "al_refset_thresholds.csv")
    m71.write(pd.DataFrame(inj), "al_refset_injection.csv")
    sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()  # noqa: E731
    (OUT / "al_refset_boot.json").write_text(json.dumps(
        {"seed": m71.SEED, "B": a_.B, "alpha": m71.ALPHA, "betik_sha256": sha(Path(__file__)), "onbelirleme_sha256": sha(PRE),
         "kapilar": "1 eğriler betik 71 = betik 75; 2 bütün katılımcı eşikleri al_thresholds.csv; 3 RMSE al_fixed_set.csv; 4 koşullu denetim = ΔI regresyonu: geçti",
         "sure_s": round(time.time() - t0)}, ensure_ascii=False, indent=1), encoding="utf-8")
    pd.set_option("display.width", 250, "display.max_columns", 40, "display.max_rows", 200)
    for ad, d in (("eşikler", T), ("kural", R), ("senaryo", pd.DataFrame(sen)), ("Türkiye", pd.DataFrame(tur)), ("tekrarlanan alan", pd.DataFrame(kiy)), ("aktarım oranı", pd.DataFrame(akt)), ("eşlemeli", pd.DataFrame(esl))):
        print("\n##", ad)
        print(d.round(3).to_string(index=False))
    print(f"süre {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
