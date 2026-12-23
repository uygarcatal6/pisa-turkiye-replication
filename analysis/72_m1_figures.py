# -*- coding: utf-8 -*-
"""
72_m1_figures.py — Makale 1 Şekil 1–3. Hiçbir sayı elle yazılmaz; hepsi betik 71/71b çıktısından okunur.

Şekil 1  2012'de mode uyumsuzluğu: problem çözme ~ çekirdek (kâğıt) ve ~ çekirdek (bilgisayar), aynı 31 sistem.
Şekil 2  Enjeksiyon testi: (a) düzey denetimi, beş döngü; (b) 2015→2025 değişim denetimi, şişme ve gerçek kazanç.
Şekil 3  Çekirdek değişimi ile artık değişimi, 47 sistem.
Girdi: data/derived/mechanisms/{mode_gap_2012, placebo_conditional_2012ps_puf}.csv; data/derived/audit_limits/al_*.csv
Çıktı: argüman verilen klasöre Figure_1..3.{png (300 dpi), tif (1200 dpi, RGB, LZW)}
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
BLUE, ORANGE, GREEN, INK, SEC, GRID = "#257de0", "#f47230", "#008f73", "#191919", "#5f5f5f", "#e4e4e4"   # turuncu yalnız «mode farklı»
plt.rcParams.update({"font.family": "Arial", "font.size": 8, "axes.edgecolor": "#b5b5b5", "axes.linewidth": .7,
                     "axes.labelcolor": INK, "text.color": INK, "xtick.color": SEC, "ytick.color": SEC,
                     "xtick.major.width": .6, "ytick.major.width": .6, "axes.titlesize": 8.5, "axes.titleweight": "bold",
                     "axes.titlelocation": "left", "axes.spines.top": False, "axes.spines.right": False,
                     "figure.facecolor": "white", "savefig.facecolor": "white"})


def save(fig, out: Path, n: int) -> None:
    png = out / f"Figure_{n}.png"
    fig.savefig(png, dpi=300)
    tmp = out / f"_f{n}.png"
    fig.savefig(tmp, dpi=1200)
    Image.open(tmp).convert("RGB").save(out / f"Figure_{n}.tif", compression="tiff_lzw", dpi=(1200, 1200))
    tmp.unlink()
    plt.close(fig)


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
    big = [com[i] for i in np.argsort(-np.abs(r0))[:8]]
    fig, ax = plt.subplots(1, 2, figsize=(6.5, 3.35), sharex=True, sharey=True)
    fig.subplots_adjust(left=.085, right=.99, bottom=.135, top=.9, wspace=.07)
    lim = (380, 575)
    ad = {"KOR": "Korea", "ITA": "Italy", "POL": "Poland", "SVN": "Slovenia", "HUN": "Hungary", "ISR": "Israel", "BRA": "Brazil",
          "ARE": "United Arab Emirates"}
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
        off = {"paper": {"KOR": (-6, 5, "right"), "ITA": (-5, 5, "right"), "HUN": (6, -4, "left"), "ISR": (6, -9, "left"), "SVN": (6, -7, "left"), "BRA": (0, 6, "center")},
               "computer": {"KOR": (-6, 5, "right"), "ITA": (-5, 5, "right"), "HUN": (6, -1, "left"), "ISR": (6, -8, "left"),
                            "POL": (11, -4, "left"), "SVN": (6, -9, "left")}}[k]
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
    G = pd.read_csv(AL / "al_genuine_gain.csv")
    I = I[(I.scope == "all") & (I.spec == "linear") & (I.lam == 0)]
    fig, ax = plt.subplots(1, 2, figsize=(6.5, 3.2), sharey=True)
    fig.subplots_adjust(left=.075, right=.985, bottom=.14, top=.9, wspace=.07)
    a = ax[0]
    lab = {2003: (13.4, .62, "right"), 2015: (25.2, .71, "left"), 2025: (24.4, .555, "center"), 2012: (44.8, .70, "center"), 2022: (47.6, .60, "left")}
    for cy, ls in ((2022, (0, (4, 1.5))), (2025, "-"), (2015, "-"), (2003, "-"), (2012, "-")):
        d = I[(I.audit == "level") & (I.cycle == cy)]
        a.plot(d.delta, 100 * d.share, color=ORANGE if cy == 2012 else BLUE, lw=2.0 if cy == 2012 else 1.5, ls=ls, zorder=4 if cy == 2012 else 3)
        x, yv, ha = lab[cy]
        a.text(x, 100 * yv, str(cy), fontsize=7.8, ha=ha, va="center", color=INK, fontweight="bold" if cy == 2012 else "normal",
               bbox=dict(facecolor="white", edgecolor="none", pad=.3), zorder=2)
    a.set_title("(a) Level audit, one cycle", pad=5)
    a.plot([], [], color=BLUE, lw=1.5, label="Core and innovative domain in the same mode")
    a.plot([], [], color=ORANGE, lw=2, label="Different modes (2012)")
    b = ax[1]
    lines = [("uncond_rmse", "Unconditional", BLUE), ("cond_press_rmse", "Conditional on core gain", GREEN)]
    for q, name, c in lines:
        d = I[(I.audit == q)]
        b.plot(d.delta, 100 * d.share, color=c, lw=1.8)
        e = G[(G.scope == "all") & (G.audit == q)]
        b.plot(e.delta, 100 * e.share, color=c, lw=1.5, ls=(0, (3, 1.6)))
    b.set_title("(b) Change audit, 2015 to 2025", pad=5)
    kw = dict(fontsize=7.3, color=INK, linespacing=1.2, va="center", bbox=dict(facecolor="white", edgecolor="none", pad=.3), zorder=2)
    b.text(44.5, 90, "Inflation,\nunconditional audit", ha="right", **kw)
    b.text(66.5, 65, "Inflation,\nconditional audit", ha="left", **kw)
    b.text(98, 50.5, "Genuine gain,\nunconditional audit", ha="right", **kw)
    b.text(98, 11, "Genuine gain, conditional audit", ha="right", **kw)
    for z in ax:
        z.axhline(80, color="#9a9a9a", lw=.7, ls=(0, (1, 2)), zorder=1)
        z.axvline(24, color="#9a9a9a", lw=.7, ls=(0, (1, 2)), zorder=1)
        z.set_xlim(0, 100); z.set_ylim(0, 102); z.set_yticks(range(0, 101, 20)); z.set_xticks(range(0, 101, 20))
        z.grid(color=GRID, lw=.5); z.set_axisbelow(True); z.tick_params(length=2.5)
        z.set_xlabel("Points added to a system's core mean")
    a.legend(loc="lower right", fontsize=7, frameon=True, facecolor="white", edgecolor="none", framealpha=.95, handlelength=2.3, borderaxespad=.35)
    ax[0].set_ylabel("Systems flagged (%)")
    save(fig, out, 2)


def fig3(out: Path) -> None:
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
    save(fig, out, 3)


if __name__ == "__main__":
    o = Path(sys.argv[1]).resolve()
    o.mkdir(parents=True, exist_ok=True)
    fig1(o); fig2(o); fig3(o)
    print("yazıldı:", [p.name for p in sorted(o.glob("Figure_*"))])
