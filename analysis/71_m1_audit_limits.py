# -*- coding: utf-8 -*-
"""
71_m1_audit_limits.py — Makale 1: yenilikçi alan denetiminin sınırları.

Ön-belirleme: analysis/ONBELIRLEME_DENETIM_SINIRLARI_2026-12-23.md (betikten önce yazıldı; sha256 özet dosyasına yazılır).
Bloklar: A enjeksiyon testi (her sistem sırayla Δ puan şişirilir) · B aktarım eğimi ve ölçme hatası düzeltmesi ·
C artığın döngüler arası kararlılığı ve güvenirliği · D 2012 mode uyumsuzluğunun bedeli.
Girdi: data/derived/mechanisms/placebo_conditional_*.csv, mode_gap_2012.csv; data/derived/cache/e1_boot_inputs_{2015,2025}.csv;
       data/derived/empirical_fixes/{l1_level_intervals.csv, e1_conditional_change.csv}
Çıktı: data/derived/audit_limits/{al_injection.csv, al_injection_systems.csv, al_thresholds.csv, al_transfer.csv,
       al_transfer_points.csv, al_stability.csv, al_fit.csv, al_mode2012.csv, al_summary.json}
Kullanım: python -I -X utf8 analysis/71_m1_audit_limits.py
Yazan: Claude Code (Opus 5.6), 2026-12-23.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parent.parent
D = ROOT / "data" / "derived"
MECH, EF = D / "mechanisms", D / "empirical_fixes"
OUT = D / "audit_limits"
PRE = ROOT / "analysis" / "ONBELIRLEME_DENETIM_SINIRLARI_2026-12-23.md"
SEED, ALPHA = 20261223, 0.10
DELTAS = np.arange(0, 151)
LAMS = [0.0, 0.25, 0.5]
CELLS = [("all", "linear"), ("all", "quadratic"), ("oecd", "linear"), ("oecd", "quadratic")]
SHOW = [0, 10, 20, 24, 30, 40, 50, 60, 80, 100]
CYCLES = [2003, 2012, 2015, 2022, 2025]


def write(df: pd.DataFrame, name: str) -> None:
    p = OUT / name
    t = p.with_suffix(".tmp")
    df.to_csv(t, index=False, encoding="utf-8")
    os.replace(t, p)


def load() -> dict[int, pd.DataFrame]:
    def rd(f):
        return pd.read_csv(MECH / f, encoding="utf-8-sig")
    d03 = rd("placebo_conditional_2003ps_puf.csv")
    d03 = d03[d03.core_def == "mat/oku/fen"].rename(columns={"ps2003": "dom"})
    d12 = rd("placebo_conditional_2012ps_puf.csv")
    d12 = d12[d12.core_def == "PUF mat/oku/fen"].rename(columns={"ps2012_puf": "dom"})
    d15 = rd("placebo_conditional_2015cps.csv").rename(columns={"cps2015_mean_weighted": "dom"})
    d22 = rd("placebo_conditional_2022.csv").rename(columns={"ct_mean": "dom"})
    d25 = rd("placebo_conditional_2025.csv").rename(columns={"cps2025_mean": "dom"})
    out = {}
    for y, d in zip(CYCLES, (d03, d12, d15, d22, d25)):
        if "resid_boot_se" not in d:
            d["resid_boot_se"] = (d.resid_hi95 - d.resid_lo95) / (2 * 1.959964) if "resid_lo95" in d else np.nan
        out[y] = d[["iso3", "scope", "spec", "core", "dom", "residual", "resid_sd", "rank_low", "resid_boot_se"]].copy()
        assert not d.duplicated(["iso3", "scope", "spec"]).any(), y
    return out


def design(c: np.ndarray, spec: str) -> np.ndarray:
    z = (c - 470.0) / 100.0                                        # ortalama kaydırma: yalnız sayısal kararlılık
    return np.column_stack([np.ones_like(z), z] + ([z ** 2] if spec == "quadratic" else []))


def resid(X: np.ndarray, y: np.ndarray) -> np.ndarray:
    q, _ = np.linalg.qr(X)
    return y - q @ (q.T @ y)


def fit(c: np.ndarray, y: np.ndarray, spec: str):
    X = design(c, spec)
    r = resid(X, y)
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    rmse = float(np.sqrt((r @ r) / (len(y) - X.shape[1])))
    slope = (b[1] + (2 * b[2] * (c - 470.0) / 100.0 if spec == "quadratic" else 0.0)) / 100.0
    return r, rmse, np.broadcast_to(slope, c.shape).copy(), 1 - (r @ r) / ((y - y.mean()) @ (y - y.mean()))


def flag(v: np.ndarray, i: int) -> bool:
    return (int((v < v[i]).sum()) + 1) / len(v) <= ALPHA


def press_stud(X: np.ndarray, y: np.ndarray):
    n, p = X.shape
    q, _ = np.linalg.qr(X)
    h = (q ** 2).sum(axis=1)
    r = y - q @ (q.T @ y)
    s2 = ((r @ r) - r ** 2 / (1 - h)) / (n - p - 1)
    return r / (1 - h), r / np.sqrt(s2 * (1 - h))


# ----------------------------------------------------------------------------- A. enjeksiyon
def inject_level(c, y, spec, lam_scale):
    """F[lam, i, Δ]: i'nin çekirdeğine Δ eklendiğinde işaretlendi mi."""
    n = len(c)
    F = np.zeros((len(LAMS), n, len(DELTAS)), dtype=bool)
    for a, lam in enumerate(LAMS):
        for i in range(n):
            for k, dl in enumerate(DELTAS):
                c1, y1 = c.copy(), y.copy()
                c1[i] += dl
                y1[i] += lam * lam_scale * dl
                F[a, i, k] = flag(resid(design(c1, spec), y1), i)
    return F


def inject_change(g25: pd.DataFrame, r15: pd.Series, rsd15: pd.Series, c15: pd.Series, spec: str):
    iso25 = list(g25.index)
    com = [i for i in iso25 if i in r15.index]
    pos = np.array([iso25.index(i) for i in com])
    c, y = g25.core.to_numpy(float), g25.dom.to_numpy(float)
    a15, s15, c0 = (s.loc[com].to_numpy(float) for s in (r15, rsd15, c15))
    k = design(c, spec).shape[1]
    keys = ["uncond_pts", "uncond_rmse", "cond_press_rmse", "cond_press_pts", "cond_stud_rmse", "cond_stud_pts"]
    F = {q: np.zeros((len(LAMS), len(com), len(DELTAS)), dtype=bool) for q in keys}
    for a, lam in enumerate(LAMS):
        for i in range(len(com)):
            for m, dl in enumerate(DELTAS):
                c1, y1 = c.copy(), y.copy()
                c1[pos[i]] += dl
                y1[pos[i]] += lam * dl
                r = resid(design(c1, spec), y1)
                rm = np.sqrt((r @ r) / (len(r) - k))
                dp, ds = r[pos] - a15, r[pos] / rm - s15
                dC = c1[pos] - c0
                X = np.column_stack([np.ones(len(com)), dC / 10.0, (c0 - 470.0) / 100.0])
                F["uncond_pts"][a, i, m], F["uncond_rmse"][a, i, m] = flag(dp, i), flag(ds, i)
                for q, d in (("rmse", ds), ("pts", dp)):
                    e, t = press_stud(X, d)
                    F[f"cond_press_{q}"][a, i, m], F[f"cond_stud_{q}"][a, i, m] = flag(e, i), flag(t, i)
    return com, F


def thr(sh: np.ndarray, q: float) -> float:
    w = np.flatnonzero(sh >= q - 1e-12)
    return float(DELTAS[w[0]]) if len(w) else np.inf


def record(F, iso, audit, cycle, scope, spec, rng, rows, thrs, sysrows):
    n = len(iso)
    for a, lam in enumerate(LAMS):
        sh = F[a].mean(axis=0)
        for k, dl in enumerate(DELTAS):
            rows.append(dict(audit=audit, cycle=cycle, scope=scope, spec=spec, lam=lam, delta=int(dl), n=n,
                             flagged=int(F[a, :, k].sum()), share=round(float(sh[k]), 6)))
        idx = rng.integers(0, n, size=(2000, n))
        bs = F[a][idx].mean(axis=1)                                 # (B, Δ)
        q = {}
        for lab, lev in (("d50", 0.5), ("d80", 0.8)):
            b = np.array([thr(s, lev) for s in bs])
            q[lab], q[lab + "_lo"], q[lab + "_hi"] = thr(sh, lev), *np.percentile(b, [2.5, 97.5], method="nearest")
        rev = int(sum((np.diff(F[a, i].astype(int)) < 0).any() for i in range(n)))
        thrs.append(dict(audit=audit, cycle=cycle, scope=scope, spec=spec, lam=lam, n=n, **q,
                         **{f"s{d}": round(float(sh[d]), 4) for d in SHOW}, systems_reverting=rev))
        if lam == 0.0:
            for i, s in enumerate(iso):
                w = np.flatnonzero(F[a, i])
                sysrows.append(dict(audit=audit, cycle=cycle, scope=scope, spec=spec, iso3=s,
                                    first_flag=int(DELTAS[w[0]]) if len(w) else np.nan))


# ----------------------------------------------------------------------------- B. aktarım eğimi
def hc3(x: np.ndarray, y: np.ndarray):
    X = np.column_stack([np.ones_like(x), x])
    XtXi = np.linalg.inv(X.T @ X)
    b = XtXi @ X.T @ y
    r = y - X @ b
    h = np.einsum("ij,jk,ik->i", X, XtXi, X)
    V = XtXi @ (X.T * (r / (1 - h)) ** 2) @ X @ XtXi
    se = float(np.sqrt(V[1, 1]))
    t = stats.t.ppf(0.975, len(x) - 2)
    return float(b[1]), se, float(b[1] - t * se), float(b[1] + t * se), float(b[0])


def transfer(data, inp, rng):
    rows, pts = [], []
    for y0, y1 in ((2015, 2025), (2003, 2025)):
        for sc, sp in CELLS:
            a, b = (data[y][(data[y].scope == sc) & (data[y].spec == sp)].set_index("iso3") for y in (y0, y1))
            com = [i for i in b.index if i in a.index]
            dC = (b.core - a.core).loc[com].to_numpy(float)
            dr = (b.residual - a.residual).loc[com].to_numpy(float)
            for lab, keep in (("with", np.ones(len(com), bool)), ("without_TUR", np.array([i != "TUR" for i in com]))):
                s, se, lo, hi, a0 = hc3(dC[keep], dr[keep])
                row = dict(pair=f"{y0}->{y1}", scope=sc, spec=sp, turkiye=lab, n=int(keep.sum()), slope=s, se_hc3=se, lo95=lo,
                           hi95=hi, intercept=a0, r=float(np.corrcoef(dC[keep], dr[keep])[0, 1]),
                           sd_dC=float(dC[keep].std(ddof=1)), sd_dr=float(dr[keep].std(ddof=1)))
                if y0 == 2015:                                      # ölçme hatası düzeltmesi
                    vxx, vxy = np.zeros(len(com)), np.zeros(len(com))
                    for y, d in ((y0, a), (y1, b)):
                        full = data[y][(data[y].scope == sc) & (data[y].spec == sp)].set_index("iso3")
                        _, _, sl, _ = fit(full.core.to_numpy(float), full.dom.to_numpy(float), sp)
                        sl = pd.Series(sl, index=full.index).loc[com].to_numpy(float)
                        q = inp[y].reindex(com)
                        assert q.core_se.notna().all(), (y, [i for i in com if i not in inp[y].index])
                        se_c, se_i, rho = (q[k].to_numpy(float) for k in ("core_se", "dom_se", "rho"))
                        vxx += se_c ** 2
                        vxy += rho * se_i * se_c - sl * se_c ** 2

                    def corr(ix):
                        S = np.cov(dC[ix], dr[ix])
                        return (S[0, 1] - vxy[ix].mean()) / (S[0, 0] - vxx[ix].mean())
                    ix = np.flatnonzero(keep)
                    bs = np.array([corr(rng.choice(ix, len(ix))) for _ in range(5000)])
                    S = np.cov(dC[ix], dr[ix])
                    row.update(slope_error_only=float(vxy[ix].mean() / S[0, 0]), rel_dC=float(1 - vxx[ix].mean() / S[0, 0]),
                               slope_corrected=float(corr(ix)), corr_lo95=float(np.percentile(bs, 2.5)),
                               corr_hi95=float(np.percentile(bs, 97.5)), mean_err_var_dC=float(vxx[ix].mean()))
                rows.append(row)
            pts += [dict(pair=f"{y0}->{y1}", scope=sc, spec=sp, iso3=i, dC=float(x), dr=float(z)) for i, x, z in zip(com, dC, dr)]
    return pd.DataFrame(rows), pd.DataFrame(pts)


# ----------------------------------------------------------------------------- C. kararlılık
def stability(data, l1, rng):
    rows, fits = [], []
    for sc in ("all", "oecd"):
        R = {y: data[y][(data[y].scope == sc) & (data[y].spec == "linear")].set_index("iso3") for y in CYCLES}
        for i, y0 in enumerate(CYCLES):
            for y1 in CYCLES[i + 1:]:
                com = [k for k in R[y0].index if k in R[y1].index]
                u, v = R[y0].residual.loc[com].to_numpy(float), R[y1].residual.loc[com].to_numpy(float)
                ix = rng.integers(0, len(com), size=(5000, len(com)))
                p = np.array([np.corrcoef(u[j], v[j])[0, 1] for j in ix])
                s = np.array([stats.spearmanr(u[j], v[j])[0] for j in ix[:2000]])
                rows.append(dict(scope=sc, y0=y0, y1=y1, n=len(com), pearson=float(np.corrcoef(u, v)[0, 1]),
                                 p_lo95=float(np.percentile(p, 2.5)), p_hi95=float(np.percentile(p, 97.5)),
                                 spearman=float(stats.spearmanr(u, v)[0]), s_lo95=float(np.percentile(s, 2.5)),
                                 s_hi95=float(np.percentile(s, 97.5))))
        four = sorted(set.intersection(*(set(R[y].index) for y in (2003, 2012, 2015, 2025))))
        for y in CYCLES:
            g = R[y]
            r, rm, sl, r2 = fit(g.core.to_numpy(float), g.dom.to_numpy(float), "linear")
            if y in (2015, 2025):
                se = l1[(l1.year == y) & (l1.scope == sc) & (l1.spec == "linear")].set_index("iso3").resid_boot_se
            else:
                se = g.resid_boot_se
            rel = float(1 - (se.astype(float) ** 2).mean() / np.var(r, ddof=1)) if se.notna().any() else np.nan
            row = dict(scope=sc, cycle=y, n=len(g), slope=float(sl[0]), r2=float(r2), rmse=rm, rmse_core_equiv=float(rm / sl[0]),
                       reliability=rel, mean_resid_se=float(np.sqrt((se.astype(float) ** 2).mean())) if se.notna().any() else np.nan)
            if y != 2022:
                h = g.loc[four]
                _, rmc, slc, r2c = fit(h.core.to_numpy(float), h.dom.to_numpy(float), "linear")
                row.update(n_common=len(four), rmse_common=rmc, slope_common=float(slc[0]), r2_common=float(r2c))
            fits.append(row)
    return pd.DataFrame(rows), pd.DataFrame(fits)


# ----------------------------------------------------------------------------- D. mode, 2012
def mode2012(data, rng):
    m = pd.read_csv(MECH / "mode_gap_2012.csv", encoding="utf-8-sig").set_index("iso3")
    g = data[2012][(data[2012].scope == "all") & (data[2012].spec == "linear")].set_index("iso3")
    com = [i for i in m.index if i in g.index]
    ps = g.dom.loc[com].to_numpy(float)
    rows, keep = [], {}
    for lab, cols in (("math+reading", ("math", "read")), ("math", ("math",))):
        for mode in ("paper", "computer"):
            c = np.mean([m.loc[com, f"{k}_{mode}"].to_numpy(float) for k in cols], axis=0)
            r, rm, sl, r2 = fit(c, ps, "linear")
            F = inject_level(c, ps, "linear", 1.0)
            sh = F[0].mean(axis=0)
            keep[(lab, mode)] = r
            rows.append(dict(core=lab, mode=mode, n=len(com), slope=float(sl[0]), r2=float(r2), rmse=rm,
                             d50=thr(sh, .5), d80=thr(sh, .8), s24=float(sh[24])))
        gap = np.mean([(m.loc[com, f"{k}_computer"] - m.loc[com, f"{k}_paper"]).to_numpy(float) for k in cols], axis=0)
        rp = keep[(lab, "paper")]
        ix = rng.integers(0, len(com), size=(5000, len(com)))
        b = np.array([np.corrcoef(gap[j], rp[j])[0, 1] for j in ix])
        rows.append(dict(core=lab, mode="gap_vs_paper_residual", n=len(com), slope=float(np.polyfit(gap, rp, 1)[0]),
                         r2=float(np.corrcoef(gap, rp)[0, 1] ** 2), rmse=float(gap.std(ddof=1)),
                         r=float(np.corrcoef(gap, rp)[0, 1]), r_lo95=float(np.percentile(b, 2.5)), r_hi95=float(np.percentile(b, 97.5)),
                         gap_mean=float(gap.mean()), gap_min=float(gap.min()), gap_max=float(gap.max())))
    return pd.DataFrame(rows)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)
    data = load()
    l1 = pd.read_csv(EF / "l1_level_intervals.csv")
    inp = {y: pd.read_csv(D / "cache" / f"e1_boot_inputs_{y}.csv").set_index("iso3") for y in (2015, 2025)}
    # Kapı 1
    for y, d in data.items():
        for (sc, sp), g in d.groupby(["scope", "spec"]):
            r, rm, _, _ = fit(g.core.to_numpy(float), g.dom.to_numpy(float), sp)
            gap = float(np.abs(r - g.residual.to_numpy(float)).max())
            assert gap < (1e-4 if y == 2022 else 1e-6), (y, sc, sp, gap)
    rows, thrs, sysrows = [], [], []
    ref = {2003: 1, 2012: 13, 2015: 5, 2025: 5}
    for y in CYCLES:
        for sc, sp in CELLS:
            g = data[y][(data[y].scope == sc) & (data[y].spec == sp)]
            c, v = g.core.to_numpy(float), g.dom.to_numpy(float)
            _, _, sl, _ = fit(c, v, sp)
            F = inject_level(c, v, sp, 1.0 if y != 2022 else float(np.median(sl)))
            assert int(F[0, :, 0].sum()) == int(np.floor(ALPHA * len(g) + 1e-9)), (y, sc, sp)          # Kapı 3
            if (sc, sp) == ("all", "linear") and y in ref:                                              # Kapı 2
                r = resid(design(c, sp), v)
                i = list(g.iso3).index("TUR")
                assert int((r < r[i]).sum()) + 1 == ref[y], y
            record(F, list(g.iso3), "level", y, sc, sp, rng, rows, thrs, sysrows)
        print("düzey", y, flush=True)
    e1 = pd.read_csv(EF / "e1_conditional_change.csv", encoding="utf-8-sig")
    for sc, sp in CELLS:
        a = data[2015][(data[2015].scope == sc) & (data[2015].spec == sp)].set_index("iso3")
        b = data[2025][(data[2025].scope == sc) & (data[2025].spec == sp)].set_index("iso3")
        com, F = inject_change(b, a.residual, a.resid_sd, a.core, sp)
        k = e1[(e1.pair == "2015->2025") & (e1.scope == sc) & (e1.spec == sp) & (e1.measure == "d_sd")].set_index("iso3")
        want = set(k.index[k.rank_cond / len(k) <= ALPHA])
        assert {com[i] for i in np.flatnonzero(F["cond_press_rmse"][0, :, 0])} == want, (sc, sp)        # Kapı 2 (koşullu)
        for q, f in F.items():
            record(f, com, q, 2025, sc, sp, rng, rows, thrs, sysrows)
        print("değişim", sc, sp, flush=True)
    write(pd.DataFrame(rows), "al_injection.csv")
    write(pd.DataFrame(sysrows), "al_injection_systems.csv")
    T = pd.DataFrame(thrs)
    write(T, "al_thresholds.csv")
    tr, pt = transfer(data, inp, rng)
    write(tr, "al_transfer.csv")
    write(pt, "al_transfer_points.csv")
    st, fi = stability(data, l1, rng)
    write(st, "al_stability.csv")
    write(fi, "al_fit.csv")
    mo = mode2012(data, rng)
    write(mo, "al_mode2012.csv")
    s = {"onbelirleme_sha256": hashlib.sha256(PRE.read_bytes()).hexdigest(),
         "betik_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), "seed": SEED, "alpha": ALPHA,
         "gates": "1 artık yeniden uydurma, 2 Türkiye sıraları ve koşullu işaret kümesi, 3 Δ=0 payı: geçti"}
    (OUT / "al_summary.json").write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8")
    pd.set_option("display.width", 250, "display.max_columns", 40, "display.max_rows", 200)
    main_rows = T[(T.scope.isin(["all", "oecd"])) & (T.spec == "linear") & (T.lam.isin([0.0, 0.25]))]
    print(main_rows.round(3).to_string(index=False))
    print(tr.round(3).to_string(index=False))
    print(st.round(3).to_string(index=False))
    print(fi.round(3).to_string(index=False))
    print(mo.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
