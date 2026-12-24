# -*- coding: utf-8 -*-
"""
72_m1_figures.py — Makale 1 Şekil 1–3 ve Ek Şekil S1. Hiçbir sayı elle yazılmaz; hepsi betik 71/71b/77/78 çıktısından okunur.

Şekil 1   2012'de mode uyumsuzluğu: problem çözme ~ çekirdek (kâğıt) ve ~ çekirdek (bilgisayar), aynı 31 sistem.
Şekil 2   Düzey denetimi, enjeksiyon eğrileri: (a) bütün katılımcılar, beş döngü; (b) dört döngüde de bulunan 25 sistem.
Şekil 3   Değişim denetimleri 2015→2025, 47 sistem, puan: (a) şişme ve gerçek kazanç; (b) yenilikçi alan yerine tekrarlanan çekirdek alan.
Şekil S1  Çekirdek değişimi ile artık değişimi, 47 sistem (ilk belirtim).
Girdi: data/derived/mechanisms/{mode_gap_2012, placebo_conditional_2012ps_puf}.csv; data/derived/audit_limits/al_*.csv
Kapı: çizilen her enjeksiyon eğrisinin %80'i ilk geçtiği nokta, eşik tablosundaki Δ80'e eşit olmalı (d80_kapisi).
Çıktı: argüman verilen klasöre Figure_{1,2,3,S1}.{png (300 dpi), tif (1200 dpi, RGB, LZW)}
Kullanım: python -I -X utf8 analysis/72_m1_figures.py <çıktı klasörü>
Yazan: Claude Code (Opus 5.6), 2026-12-23.
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from PIL import Image  # noqa: E402

HERE = Path(__file__).resolve().parent
_s = importlib.util.spec_from_file_location("m71", HERE / "71_m1_audit_limits.py")
m = importlib.util.module_from_spec(_s)
_s.loader.exec_module(m)
AL = m.OUT
DONGU = {2003: "#5a9cea", 2015: "#1f6fcb", 2022: "#1f6fcb", 2025: "#0b3a73"}   # aynı mode: tek mavi, geç döngü koyu
BLUE, ORANGE, GREEN, INK, SEC, GRID = "#257de0", "#f47230", "#008f73", "#191919", "#5f5f5f", "#e4e4e4"   # turuncu yalnız «mode farklı»
plt.rcParams.update({"font.family": "Arial", "font.size": 8, "axes.edgecolor": "#b5b5b5", "axes.linewidth": .7,
                     "axes.labelcolor": INK, "text.color": INK, "xtick.color": SEC, "ytick.color": SEC,
                     "xtick.major.width": .6, "ytick.major.width": .6, "axes.titlesize": 8.5, "axes.titleweight": "bold",
                     "axes.titlelocation": "left", "axes.spines.top": False, "axes.spines.right": False,
                     "figure.facecolor": "white", "savefig.facecolor": "white"})


def save(fig, out: Path, n: int | str) -> None:
    png = out / f"Figure_{n}.png"
    fig.savefig(png, dpi=300)
    tmp = out / f"_f{n}.png"
    fig.savefig(tmp, dpi=1200)
    Image.open(tmp).convert("RGB").save(out / f"Figure_{n}.tif", compression="tiff_lzw", dpi=(1200, 1200))
    tmp.unlink()
    plt.close(fig)


def d80_kapisi(d: pd.DataFrame, d80: float, ad: str) -> None:
    """Eğrinin %80'i ilk geçtiği nokta eşik tablosundaki değere eşit mi?"""
    ilk = float(d[d.share >= .8 - 1e-9].delta.min())
    assert ilk == float(d80), (ad, ilk, d80)


def eksen(z, xmax: int) -> None:
    z.axhline(80, color="#9a9a9a", lw=.7, ls=(0, (1, 2)), zorder=1)
    z.axvline(24, color="#9a9a9a", lw=.7, ls=(0, (1, 2)), zorder=1)
    z.set_xlim(0, xmax); z.set_ylim(0, 102); z.set_yticks(range(0, 101, 20)); z.set_xticks(range(0, xmax + 1, 10 if xmax < 100 else 20))
    z.grid(color=GRID, lw=.5); z.set_axisbelow(True); z.tick_params(length=2.5)
    z.set_xlabel("Points added to a system's core mean")


def fig1(out: Path) -> None:
    g = pd.read_csv(m.MECH / "mode_gap_2012.csv", encoding="utf-8-sig").set_index("iso3")
    ps = m.load()[2012]
    ps = ps[(ps.scope == "all") & (ps.spec == "linear")].set_index("iso3").dom
    com = [i for i in g.index if i in ps.index]
    y = ps.loc[com].to_numpy(float)
    mo = pd.read_csv(AL / "al_mode2012.csv")
    mo = mo[mo.core == "math+reading"].set_index("mode")
    core = {k: g.loc[com, [f"math_{k}", f"read_{k}"]].mean(axis=1).to_numpy(float) for k in ("paper", "computer")}
    r0 = m.fit(core["paper"], y, "linear")[0]
    big = [com[i] for i in np.argsort(-np.abs(r0))[:8]] + ["ESP"]      # İspanya ayrıca etiketli
    assert len(set(big)) == 9
    fig, ax = plt.subplots(1, 2, figsize=(6.5, 3.35), sharex=True, sharey=True)
    fig.subplots_adjust(left=.085, right=.99, bottom=.135, top=.9, wspace=.07)
    lim = (380, 575)
    ad = {"KOR": "Korea", "ITA": "Italy", "POL": "Poland", "SVN": "Slovenia", "HUN": "Hungary", "ISR": "Israel", "BRA": "Brazil",
          "ARE": "United Arab Emirates", "ESP": "Spain"}
    for a, k, t in zip(ax, ("paper", "computer"), ("(a) Core on paper (modes differ)", "(b) Core on computer (modes match)")):
        x = core[k]
        r, rm, sl, r2 = m.fit(x, y, "linear")
        q = mo.loc[k]
        assert len(com) == int(q.n) and abs(rm - q.rmse) < 1e-9
        b = np.polyfit(x, y, 1)
        xx = np.array([380, 575])
        a.fill_between(xx, np.polyval(b, xx) - rm, np.polyval(b, xx) + rm, color="#eef3f9" if k == "computer" else "#fdf0e8", lw=0, zorder=0)
        a.plot(xx, np.polyval(b, xx), color=BLUE if k == "computer" else ORANGE, lw=1.4, zorder=1)
        hi = np.array([i in big for i in com])
        a.scatter(x[~hi], y[~hi], s=20, color="#a9a9a9", edgecolor="white", linewidth=.6, zorder=3)
        a.scatter(x[hi], y[hi], s=26, color=BLUE if k == "computer" else ORANGE, edgecolor="white", linewidth=.7, zorder=4)
        off = {"paper": {"KOR": (-6, 5, "right"), "ITA": (-5, 5, "right"), "HUN": (6, -4, "left"), "ISR": (6, -9, "left"), "SVN": (6, -7, "left"), "BRA": (0, 6, "center"), "ESP": (-2, -12, "center")},
               "computer": {"KOR": (-6, 5, "right"), "ITA": (-5, 5, "right"), "HUN": (6, -1, "left"), "ISR": (6, -8, "left"),
                            "POL": (11, -4, "left"), "SVN": (6, -9, "left"), "ESP": (-6, 2, "right")}}[k]
        for i, s in enumerate(com):
            if hi[i]:
                dx, dy, ha = off.get(s, (6, -3, "left"))
                a.annotate(ad[s], (x[i], y[i]), xytext=(dx, dy), textcoords="offset points", fontsize=7, color=INK, zorder=5, ha=ha)
        a.text(.03, .97, f"RMSE {rm:.1f} points\n$R^2$ = {f"{r2:.2f}".lstrip("0")}\nInflation flagged in 80%\nof systems: {q.d80:.0f} points", transform=a.transAxes,
               va="top", fontsize=7.5, color=INK, linespacing=1.35)
        a.set_title(t, pad=5)
        a.set_xlim(*lim); a.set_ylim(*lim)
        a.set_xticks(range(400, 551, 50)); a.set_yticks(range(400, 551, 50))
        a.grid(color=GRID, lw=.5); a.set_axisbelow(True); a.tick_params(length=2.5)
        a.set_xlabel("Core mean (mathematics and reading), PISA points")
    ax[0].set_ylabel("Problem-solving mean, PISA points")
    save(fig, out, 1)


def fig2(out: Path) -> None:
    I = pd.read_csv(AL / "al_injection.csv")
    I = I[(I.scope == "all") & (I.spec == "linear") & (I.lam == 0) & (I.audit == "level")]
    T = pd.read_csv(AL / "al_thresholds.csv")
    T = T[(T.scope == "all") & (T.spec == "linear") & (T.lam == 0) & (T.audit == "level")].set_index("cycle")
    J = pd.read_csv(AL / "al_refset_injection.csv")
    J = J[(J.set == "ortak25") & (J.audit == "level") & (J.lam == 0)]
    U = pd.read_csv(AL / "al_refset_thresholds.csv")
    U = U[(U.set == "ortak25") & (U.audit == "level") & (U.lam == 0)].set_index("cycle")
    fig, ax = plt.subplots(1, 2, figsize=(6.5, 3.2), sharey=True)
    fig.subplots_adjust(left=.075, right=.985, bottom=.14, top=.9, wspace=.07)
    kw = dict(fontsize=7.8, va="center", color=INK, bbox=dict(facecolor="white", edgecolor="none", pad=.3))
    lab = [{2003: (13.6, 62, "right"), 2015: (29.6, 86.6, "left"), 2025: (31.2, 67, "right"), 2012: (39.4, 67, "left"), 2022: (46.6, 60, "left")},
           {2003: (20.4, 91, "right"), 2015: (6.9, 37.5, "right"), 2025: (12.2, 21.5, "left"), 2012: (26.4, 68, "left")}]
    for a, D, E, L in ((ax[0], I, T, lab[0]), (ax[1], J, U, lab[1])):
        for cy in [c for c in (2022, 2003, 2015, 2025, 2012) if c in E.index]:
            d = D[D.cycle == cy]; d80_kapisi(d, E.loc[cy, "d80"], f"fig2 {cy}")
            a.plot(d.delta, 100 * d.share, color=ORANGE if cy == 2012 else DONGU[cy], lw=2.0 if cy == 2012 else 1.6,
                   ls=(0, (4, 1.5)) if cy == 2022 else "-", zorder=4 if cy == 2012 else 3)
            x, yv, ha = L[cy]
            a.text(x, yv, str(cy), ha=ha, fontweight="bold" if cy == 2012 else "normal", zorder=2, **kw)
        eksen(a, 70)
    ax[0].set_title("(a) All participating systems", pad=5)
    ax[1].set_title("(b) The same 25 systems", pad=5)
    ax[1].plot([], [], color=DONGU[2015], lw=1.6, label="Core and innovative domain in the same mode")
    ax[1].plot([], [], color=ORANGE, lw=2, label="Different modes (2012)")
    ax[1].legend(loc="lower right", fontsize=7, frameon=True, facecolor="white", edgecolor="none", framealpha=.95, handlelength=2.3, borderaxespad=.35)
    ax[0].set_ylabel("Systems flagged (%)")
    save(fig, out, 2)


def fig3(out: Path) -> None:
    J = pd.read_csv(AL / "al_refset_injection.csv")
    J = J[J.lam == 0].set_index(["set", "audit"]).sort_index()
    U = pd.read_csv(AL / "al_refset_thresholds.csv")
    U = U[U.lam == 0].set_index(["set", "audit"]).sort_index()
    G = pd.read_csv(AL / "al_gain_curves.csv")
    fig, ax = plt.subplots(1, 2, figsize=(6.5, 3.2), sharey=True)
    fig.subplots_adjust(left=.075, right=.985, bottom=.14, top=.9, wspace=.07)
    kw = dict(fontsize=7.3, color=INK, linespacing=1.2, va="center", zorder=5)
    ak = dict(kw, zorder=2, bbox=dict(facecolor="white", edgecolor="none", pad=.3))
    a = ax[0]
    for q, c in (("uncond_pts", BLUE), ("cond_press_pts", GREEN)):
        d = J.loc[("ortak47", q)]; d80_kapisi(d, U.loc[("ortak47", q), "d80"].iloc[0], q)
        a.plot(d.delta, 100 * d.share, color=c, lw=1.9, zorder=4)
        lo, hi = (G[(G.audit == q) & np.isclose(G.g, g)].set_index("delta").share for g in (0, -.3))
        assert len(lo) == len(hi) == 101
        a.fill_between(lo.index, 100 * np.minimum(lo, hi), 100 * np.maximum(lo, hi), color=c, alpha=.20, lw=0, zorder=2)
        a.plot(hi.index, 100 * hi, color=c, lw=.8, alpha=.75, zorder=3)
    a.text(33, 92, "Inflation,\nunconditional audit", ha="right", **ak)
    a.text(46.5, 71, "Inflation,\nconditional audit", ha="left", **ak)
    a.text(98, 30, "Genuine gain,\nunconditional audit", ha="right", **kw)
    a.text(98, 5.5, "Genuine gain, conditional audit", ha="right", **kw)
    a.set_title("(a) Inflation and genuine gains", pad=5)
    b = ax[1]
    for st, ad, c, ls, lw in (("kiyas_math", "Mathematics", "#8a8a8a", "-", 1.4), ("kiyas_reading", "Reading", "#5f5f5f", (0, (4, 1.6)), 1.4),
                              ("kiyas_science", "Science", "#2f2f2f", (0, (1.2, 1.2)), 1.5), ("ortak47", "Innovative domain", GREEN, "-", 1.9)):
        d = J.loc[(st, "cond_press_pts")]; d80_kapisi(d, U.loc[(st, "cond_press_pts"), "d80"].iloc[0], st)
        b.plot(d.delta, 100 * d.share, color=c, ls=ls, lw=lw, label=ad, zorder=4 if st == "ortak47" else 3)
    h, l = b.get_legend_handles_labels()
    b.legend([h[3]] + h[:3], [l[3]] + l[:3], title="Domain used as the audit", title_fontsize=7.3, alignment="left", loc="lower right", fontsize=7.3, frameon=True,
             facecolor="white", edgecolor="none", framealpha=.95, handlelength=2.6, borderaxespad=.5)
    b.set_title("(b) Conditional audit, by domain", pad=5)
    for z in ax:
        eksen(z, 100)
    ax[0].set_ylabel("Systems flagged (%)")
    save(fig, out, 3)


def figS1(out: Path) -> None:
    P = pd.read_csv(AL / "al_transfer_points.csv")
    P = P[(P.pair == "2015->2025") & (P.scope == "all") & (P.spec == "linear")].set_index("iso3")
    T = pd.read_csv(AL / "al_transfer.csv")
    T = T[(T.pair == "2015->2025") & (T.scope == "all") & (T.spec == "linear")].set_index("turkiye")
    w, wo = T.loc["with"], T.loc["without_TUR"]
    assert len(P) == int(w.n) == 47
    fig, a = plt.subplots(figsize=(5.4, 3.7))
    fig.subplots_adjust(left=.115, right=.985, bottom=.125, top=.975)
    a.axhline(0, color="#b5b5b5", lw=.7); a.axvline(0, color="#b5b5b5", lw=.7)
    xx = np.array([-49, 55])
    a.plot(xx, w.intercept + w.slope * xx, color=INK, lw=1.3, zorder=2)
    a.plot(xx, wo.intercept + wo.slope * xx, color=SEC, lw=1.2, ls=(0, (4, 2)), zorder=2)
    t = P.index == "TUR"
    a.scatter(P.dC[~t], P.dr[~t], s=24, color=BLUE, edgecolor="white", linewidth=.7, zorder=3)
    a.scatter(P.dC[t], P.dr[t], s=46, color=ORANGE, edgecolor="white", linewidth=.8, zorder=4)
    a.annotate("Türkiye", (P.dC["TUR"], P.dr["TUR"]), xytext=(0, -14), textcoords="offset points", fontsize=8, ha="center", fontweight="bold")
    names = {"LVA": ("Latvia", 6, -3, "left"), "THA": ("Thailand", -6, -2, "right"), "LTU": ("Lithuania", 6, -4, "left"), "BRA": ("Brazil", 6, -4, "left"),
             "SGP": ("Singapore", 6, -2, "left"), "USA": ("United States", -6, -4, "right"), "KOR": ("Korea", -6, -4, "right"),
             "ARE": ("United Arab Emirates", 6, -3, "left"), "MAC": ("Macao (China)", 6, -3, "left"), "FIN": ("Finland", -6, -3, "right")}
    for s, (nm, dx, dy, ha) in names.items():
        a.annotate(nm, (P.dC[s], P.dr[s]), xytext=(dx, dy), textcoords="offset points", fontsize=7, color=SEC, ha=ha)
    f = lambda v: f"{v:.2f}".replace("-", "−")  # noqa: E731
    a.plot([], [], color=INK, lw=1.3, label=f"All 47 systems: slope {f(w.slope)}, 95% CI [{f(w.lo95)}, {f(w.hi95)}]")
    a.plot([], [], color=SEC, lw=1.2, ls=(0, (4, 2)), label=f"Without Türkiye: slope {f(wo.slope)}, 95% CI [{f(wo.lo95)}, {f(wo.hi95)}]")
    a.legend(loc="lower left", fontsize=7, frameon=True, facecolor="white", edgecolor="none", framealpha=.95, handlelength=2.4, borderaxespad=.3)
    a.set_xlim(-51, 57); a.set_ylim(-42, 42)
    a.set_xlabel("Change in core mean, 2015 to 2025 (PISA points)")
    a.set_ylabel("Change in innovative-domain residual (points)")
    a.grid(color=GRID, lw=.5); a.set_axisbelow(True); a.tick_params(length=2.5)
    save(fig, out, "S1")


if __name__ == "__main__":
    o = Path(sys.argv[1]).resolve()
    o.mkdir(parents=True, exist_ok=True)
    fig1(o); fig2(o); fig3(o); figS1(o)
    print("yazıldı:", [p.name for p in sorted(o.glob("Figure_*"))])
