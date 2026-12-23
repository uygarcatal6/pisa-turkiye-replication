# -*- coding: utf-8 -*-
"""
74 — Makale 1: mikroveriden hesaplanan ortalamaların yayımlanmış değerlerle karşılaştırılması.

Soru: yeniden hesaplanan ortalamalar her döngü ve alanda yayımlananlarla uyuşuyor mu?
2003 problem çözme ortalamaları bu betiğe kadar yayımlanmış tabloyla hiç karşılaştırılmamıştı (23 Ara 2026'da fark edildi).
Bu bir veri denetimidir, analiz değildir; hiçbir sonuç değişmez.

Girdiler (diskte):
  data/derived/mechanisms/placebo_conditional_2003ps_puf.csv   (betik 31)
  data/derived/mechanisms/placebo_conditional_2012ps_puf.csv   (betik 33)
  data/derived/placebo_backbone/cps2015_crosscheck_oecd_volv.csv (betik 24)
  data/derived/analysis_panel.csv · data/derived/ontrend/pisa2003_science_published.csv
  data/derived/audit_limits/ps2003_published_nces.csv          (--nces ile bir kez üretilir)
  data/pisa_microdata/2012/INT_STU12_DEC03.zip                 (yalnız CNT sütunu: ülke başına öğrenci sayısı)
Kaynak (2003 yayımlanmış): NCES, Digest of Education Statistics 2007, Table 389
  https://nces.ed.gov/programs/digest/d07/tables/dt07_389.asp (kaynağı: OECD, Problem Solving for Tomorrow's World)
Çıktı: data/derived/audit_limits/al_data_checks.json
Kullanım: python -I -X utf8 analysis/74_m1_veri_denetimleri.py [--nces <dt07_389.html>]
Yazan: Claude Opus 5.6 (CC ana oturum), 2026-12-23.
"""
from __future__ import annotations

import collections
import hashlib
import html
import json
import re
import sys
import zipfile
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DER = ROOT / "data" / "derived"
OUT = DER / "audit_limits"
NCES_CSV = OUT / "ps2003_published_nces.csv"
URL = "https://nces.ed.gov/programs/digest/d07/tables/dt07_389.asp"
AD = {"Australia": "AUS", "Austria": "AUT", "Belgium": "BEL", "Canada": "CAN", "Czech Republic": "CZE", "Denmark": "DNK", "Finland": "FIN",
      "France": "FRA", "Germany": "DEU", "Greece": "GRC", "Hungary": "HUN", "Iceland": "ISL", "Ireland": "IRL", "Italy": "ITA", "Japan": "JPN",
      "Korea, Republic of": "KOR", "Luxembourg": "LUX", "Mexico": "MEX", "Netherlands": "NLD", "New Zealand": "NZL", "Norway": "NOR",
      "Poland": "POL", "Portugal": "PRT", "Slovak Republic": "SVK", "Spain": "ESP", "Sweden": "SWE", "Switzerland": "CHE", "Turkey": "TUR",
      "United Kingdom 3": "GBR", "United States": "USA", "Brazil": "BRA", "Hong Kong-China": "HKG", "Indonesia": "IDN", "Latvia": "LVA",
      "Liechtenstein": "LIE", "Macao-China": "MAC", "Russian Federation": "RUS", "Serbia and Montenegro": "YUG", "Thailand": "THA",
      "Tunisia": "TUN", "Uruguay": "URY"}


def nces(path: str) -> None:
    raw = Path(path).read_bytes()
    s = re.sub(r"(?is)<(script|style).*?</\1>", "", raw.decode("latin-1"))
    rows = []
    for r in re.findall(r"(?is)<tr.*?</tr>", s):
        c = [re.sub(r"\s+", " ", html.unescape(re.sub(r"(?s)<[^>]+>", " ", x))).strip() for x in re.findall(r"(?is)<t[dh].*?</t[dh]>", r)]
        c = [x for x in c if x]
        if c and c[0] in AD:
            assert len(c) == 25, (c[0], len(c))                    # ad + 12 (ortalama, SE) çifti
            rows.append(dict(iso3=AD[c[0]], name_in_source=c[0], ps2003=int(c[19]), ps2003_se=float(c[20].strip("()"))))
    assert len(rows) == len(AD) == 41, len(rows)
    pd.DataFrame(rows).to_csv(NCES_CSV, index=False)
    (OUT / "ps2003_published_nces_source.json").write_text(json.dumps(
        {"url": URL, "table": "NCES Digest of Education Statistics 2007, Table 389 (problem solving, total)", "html_sha256": hashlib.sha256(raw).hexdigest(),
         "n_rows": len(rows)}, indent=1), encoding="utf-8")


def yuvarla(x: float) -> int:
    return int(x + 0.5)                                             # yayım yuvarlaması; Python'un çift sayıya yuvarlaması değil


def main() -> None:
    if "--nces" in sys.argv:
        nces(sys.argv[sys.argv.index("--nces") + 1])
    q: dict = {}
    MECH = DER / "mechanisms"
    panel = pd.read_csv(DER / "analysis_panel.csv")

    # 2003: problem çözme (NCES) ve çekirdek (panel mat/oku + fen dosyası)
    a = pd.read_csv(MECH / "placebo_conditional_2003ps_puf.csv", encoding="utf-8-sig")
    a = a[(a.scope == "all") & (a.spec == "linear") & (a.core_def == "mat/oku/fen")].set_index("iso3")
    p = pd.read_csv(NCES_CSV).set_index("iso3")
    x = a.join(p, rsuffix="_pub", how="left"); assert x.ps2003_pub.notna().all() and len(x) == 36
    q["ps2003"] = dict(n=len(x), equal_after_rounding=int(sum(yuvarla(u) == v for u, v in zip(x.ps2003, x.ps2003_pub))),
                       exceptions={k: dict(computed=round(float(u), 2), published=int(v)) for k, u, v in zip(x.index, x.ps2003, x.ps2003_pub) if yuvarla(u) != v},
                       max_abs_diff=round(float((x.ps2003 - x.ps2003_pub).abs().max()), 3), se_max_abs_diff=round(float((x.ps2003_se - x.ps2003_se_pub).abs().max()), 3))
    s03 = pd.read_csv(DER / "ontrend" / "pisa2003_science_published.csv").set_index("iso3")["mean"]
    m03 = panel[panel.cycle == 2003].set_index("iso3")
    core = pd.concat([m03.math_mean, m03.reading_mean, s03.rename("s")], axis=1).dropna().mean(axis=1)
    d = (a.core - core.reindex(a.index)); assert d.notna().all()
    q["core2003"] = dict(n=len(d), max_abs_diff=round(float(d.abs().max()), 4))

    # 2012: problem çözme (OECD 2014) ve çekirdek (CBA dosyası ile yayımlanmış tam örneklem)
    b = pd.read_csv(MECH / "placebo_conditional_2012ps_puf.csv", encoding="utf-8-sig")
    b = b[(b.scope == "all") & (b.spec == "linear")]
    u = b[b.core_def == "PUF mat/oku/fen"].set_index("iso3"); w = b[b.core_def == "panel yayimlanmis mat/oku/fen"].set_index("iso3")
    esit = [yuvarla(i) == int(j) for i, j in zip(u.ps2012_puf, u.ps2012_published)]
    q["ps2012"] = dict(n=len(u), equal_after_rounding=int(sum(esit)), exceptions={k: dict(computed=round(float(u.ps2012_puf[k]), 2), published=int(u.ps2012_published[k]))
                                                                               for k, e in zip(u.index, esit) if not e})
    f = (u.core - w.core).dropna()
    q["core2012"] = dict(n=len(f), equal_within_0_01=int((f.abs() < .01).sum()), no_published_core=sorted(set(u.index) - set(f.index)),
                         exceptions={k: round(float(v), 2) for k, v in f.items() if abs(v) >= .01})
    c = collections.Counter()
    z = zipfile.ZipFile(ROOT / "data" / "pisa_microdata" / "2012" / "INT_STU12_DEC03.zip")
    with z.open([n for n in z.namelist() if n.lower().endswith(".txt")][0]) as fh:
        for ln in fh:
            c[ln[:3].decode()] += 1                                 # CNT: sütun 1–3 (PISA2012_SPSS_student.txt)
    ren = {"TWN": "TAP"}
    n_cba, n_main = u.n_students.astype(int), pd.Series({k: c[ren.get(k, k)] for k in u.index})
    assert (n_main > 0).all(), n_main[n_main == 0]
    q["students2012"] = dict(systems_with_smaller_file={k: [int(n_cba[k]), int(n_main[k])] for k in u.index if n_cba[k] != n_main[k]}, n_same=int((n_cba == n_main).sum()))

    # 2015: işbirlikli problem çözme (OECD 2017)
    v = pd.read_csv(DER / "placebo_backbone" / "cps2015_crosscheck_oecd_volv.csv", encoding="utf-8-sig").dropna(subset=["ours", "volv_published"])
    q["cps2015"] = dict(n=len(v), equal_after_rounding=int((v.ours - v.volv_published).abs().le(.5).sum()), max_abs_diff=round(float((v.ours - v.volv_published).abs().max()), 3))
    # 2025: mikroveri ile yayımlanmış (betik 35'in kapısı)
    k = json.loads((MECH / "ict_covariate_2025_summary.json").read_text(encoding="utf-8"))["validation_cmps_vs_panel"]
    q["cmps2025"] = dict(n=k["n_matched"], max_abs_diff=k["max_abs_diff"])
    q["betik_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    (OUT / "al_data_checks.json").write_text(json.dumps(q, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(q, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
