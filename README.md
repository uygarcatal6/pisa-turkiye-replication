# PISA trends in Türkiye, 2003–2025: replication code and derived data

This repository holds the analysis code and the **country-level derived data** behind a study of
Türkiye's PISA results between 2003 and 2025: placebo-domain comparisons, synthetic control and
difference-in-differences checks, exclusion and sampling-frame analyses, effort and timing indicators,
and robustness and power analyses.

Raw PISA files are **not** redistributed. They are public and can be downloaded from the OECD.
No student- or school-level records are included. All tables in `data/derived/` are aggregates
(countries, cycles, strata or school types) computed from the OECD public-use files and published OECD tables.

## Contents

| Path | What |
| :--- | :--- |
| `analysis/` | Analysis scripts (Python and R), numbered roughly in the order they were written. `_pisa_puf.py` is the shared reader and BRR/Rubin estimator for PISA public-use files. `run_all.py` runs the pipeline in dependency order. |
| `analysis/RESULTS*.md` | Working notes that document each analysis phase (in Turkish). |
| `data/derived/` | Derived data written by the scripts (CSV/JSON). `data/derived/README.md` and the other `*_README.md` files describe them. |
| `requirements.txt`, `analysis/R_PACKAGES.txt` | Python and R package versions. |

Comments and working notes are mostly in Turkish. Each script's header lists its inputs and outputs.

## Reproducing

1. Python 3.13 and `pip install -r requirements.txt`. The R steps (synthetic control, `did`, `synthdid`) need R 4.x
   and the packages in `analysis/R_PACKAGES.txt`.
2. Download the raw inputs to the paths named in the script headers (relative to the repository root):
   PISA student and school public-use files under `data/pisa_microdata/<year>/`, OECD report tables under
   `data/pisa/<year>/`, and governance indicators (World Bank WGI, Transparency International CPI) under
   `data/governance/`.
3. From the repository root, run `python analysis/run_all.py --dry-run` to see the steps, then
   `python analysis/run_all.py` (light steps; heavy microdata steps reuse cached outputs) or `--heavy` for the full pipeline.
   Heavy steps unpack large `.sav` files into the system temp folder; set `PISA_WORK` (scripts 07, 12a, 12b) or
   `PISA_TMP` (scripts 35, 43–45, 48–51) to use another location. R scripts can be pointed at the repository root
   with `PISA_ROOT`.

Some script headers mention files that are not part of this repository: literature PDFs, manuscripts and
internal verification notes. They are not needed to reproduce the derived data.

For anonymity, comments and notes in this copy were edited: the author's name, local paths, internal file references and
most review notes were removed. Code logic and data values are unchanged, except for the hard-coded root and temp folders,
which now resolve relative to the repository. SHA-256 values quoted in the notes refer to the unedited originals.

## Additions of December 2026: how much inflation can the audit detect?

| Path | What |
| :--- | :--- |
| `analysis/ONBELIRLEME_DENETIM_SINIRLARI_2026-12-23.md` | Plan of these analyses, blocks A to G (in Turkish). Blocks were added one at a time; the choices of each were fixed in writing before it was run, with the results of the earlier blocks known. |
| `analysis/ONBELIRLEME_BASVURU_KUMESI_2026-12-23.md` | Plan of blocks H and I (in Turkish), written the same day after a review of a draft: fixed sets of systems, the threshold rule, scenarios of genuine gains, and a repeated domain. |
| `analysis/71_…` to `analysis/80_…` | Injection test and thresholds (71), fixed sets and genuine gains (71b), figures (72), checks of the transfer slope, of the flagging rule, and of the 2012 comparison with Shanghai included (73), checks against published means (74), bootstrap intervals of the thresholds (75, 75b), two checks added after a recomputation with separate code (76), thresholds in fixed sets of systems with the threshold rule, the scenarios, and the repeated domain (77), system-level detail for the figures (78), two comparisons repeated in identical systems, the 2022 result and change against level audits (79), and a description of the systems behind the rise of the level threshold from 24 to 42 points between 2015 and 2025 in the 47 systems with data in both cycles (80). There is no written plan for 79 and 80. |
| `analysis/RESULTS_DENETIM_SINIRLARI.md` | Summary of the results (in Turkish). |
| `data/derived/audit_limits/` | Output of these scripts. |
| `data/derived/cache/e1_boot_inputs_2015.csv`, `…_2025.csv` | Country means, standard errors, and error correlations read by script 71. |

Scripts 71 to 73 and 75 to 80 need only the files in this repository; run them in the order 71, 71b, 73, 75, 75b, 76, 77, 78, 79, 80, 72
(scripts 75 and 77 with `--B 10000`, about 10 and 5 minutes on eight cores; script 72 takes an output folder as its argument).
Script 74 also needs the OECD's public-use files of 2012. The checksums of scripts and plans stored in the JSON files of
`data/derived/audit_limits/` are those of the originals; the copies here of the plans and of scripts 71, 74, 75, and 80 were edited
for anonymity and have different ones.

## Small cells

Tables that report counts or estimates for school-type strata with fewer than five sampled schools are not
published here: `data/derived/turkiye_school_type_composition.csv`, `data/derived/empirical_fixes/e6_strata_map.csv`
and `data/derived/empirical_fixes/e9_school_type_sector.csv`. Scripts 08, 48 and 50 rebuild them from the OECD
public-use files. Weighted population shares of these strata remain in
`data/derived/turkiye_composition_drift.csv` and `data/derived/empirical_fixes/e6_trough_decomposition.csv` (shares only,
no counts or scores).

## Licence

Code (`*.py`, `*.R`): MIT. Derived data and documentation: CC BY 4.0. See `LICENSE`. The underlying PISA data are
© OECD and remain under the OECD's terms.
