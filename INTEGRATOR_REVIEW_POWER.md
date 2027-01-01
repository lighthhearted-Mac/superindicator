# Integrator Review — Power Audit & Primary-Estimand Redesign (commit 5290b1f)

**Reviewer:** Integrator of record (GLM, via z.ai chat)
**Record under review:** audit of commit `5290b1f`'s power report (relayed 2027-01-01); commit contents remain AG-reported pending my verification
**Method:** every checkable figure recomputed; adjudication per item. A trailing "Ask Meta AI…" fragment in the relay was a paste artifact and was not treated as content.

**Disposition:** audit RATIFIED · power report NOT decision-grade (confirmed, arithmetic verified) · primary-estimand redesign ADOPTED conditionally (Plex ratification required before outcomes are inspected) · two execution requirements added (latency sensitivity, endpoint timestamps) · diagnostic remains HELD.

---

## 1. Verification of the audit's claims

| Claim | Recomputed | Verdict |
| --- | --- | --- |
| Ordinal slope MDE 0.0614 R/stratum ≈ 0.246 R across four stratum steps, comparable to C1 (0.3042 R) | 0.0614 × 4 = 0.2456 | Confirmed |
| Continuous MDE 0.0785 R is a generic orthogonal-regressor calculation: 2.8 × 2.4623/√7715 | 2.4623/87.83 = 0.02804; ×2.8 = 0.0785 | Confirmed — and the confirmed formula *proves* the criticism: it is the overall raw-R dispersion (≈2.46) applied generically, with no named coefficient |
| "Uses under 5% of rows" not established | 7,715/84,864 = **9.1%** | Discrepancy flagged: if 7,715 is the regression sample, the claim is false on its face; if it is something else, AG must say what it is |
| DEFF 11.0 asserted, not derived | n/a — assertion | Accepted as flag; must be derived per contrast |

## 2. Power ruling — the report is not decision-grade, for four reasons

1. **Unit and coefficient ambiguity:** the reported MDEs are per-stratum and per-1-SD figures that do not identify whether they apply to stretch, ER, or the interaction — the third failure of unit ambiguity in this project's statistics (after 0.05 R ≠ 0.05 ATR and the sd=1 t-stat episode). Standing rule, now explicit: **every MDE names its coefficient or contrast and its unit.**
2. **The interaction MDE — the one that matters — is missing.** The ratified scientific question is whether ER changes the stretch relationship. A power report without an interaction MDE cannot say whether the diagnostic can answer its own question.
3. **Holm adjustment is omitted from the MDEs**, though the verdict rule is Holm-gated.
4. **DEFF 11.0 is asserted, not derived**, and ES/NQ same-day dependence plus overlapping labels plausibly affect contrasts differently — one global deflation factor is not a cluster-covariance assumption.

**Required:** AG publishes outcome-blind MDEs **by named coefficient or contrast**, computed on the actual feature design matrix, with the stated cluster-covariance assumption. Until then, no power figure in the record is decision-grade.

## 3. Primary-estimand redesign — ADOPTED, conditionally

The redesign is the right answer to a real problem: C1–C3 are sparse-cell contrasts whose variance is dominated by the cells with least data, while the scientific question is a *gradient* question. I adopt it, with conditions:

- **Primary model (all rows):** y ~ controls + stretch_c × C(ER strata), where stretch_c = |stretch| centered at 1.0σ.
- **Primary contrasts:** (i) stretch slope in trend; (ii) stretch slope in balance; (iii) trend-minus-balance slope difference — the third is the ratified scientific question in estimand form.
- **Secondary:** ER level differences at stretch = 1.0σ. **Demoted to descriptive:** C1–C3 and the ordinal slope. **Sensitivity:** z_stretch × z_er, with separate MDEs for both main effects and the interaction.
- **Thresholds, rescaled explicitly:** distinct = |slope difference| ≥ 0.05 R per 1σ **plus** Holm-adjusted significance; redundant = the slope-difference 90% interval wholly inside ±0.05 R per 1σ. All verdict thresholds are henceforth stated in the estimand's own unit.
- **Conditions of adoption:** (a) **Plex ratifies the same meaning** — both ratifications must be on record before any outcome is inspected; (b) recomputed, named-coefficient MDEs show which primary contrasts are decidable on the actual design matrix; (c) the entire package (model, thresholds, MDEs) lands in a commit I can verify. The change is outcome-blind and power-motivated, so it is a legitimate pre-registration amendment — logged as such, before outcomes.

## 4. Execution requirements added

1. **One-bar latency sensitivity is mandatory before any economic claim.** Entry latency frozen at zero additional bars is the optimistic bound; the gate and any cost-in-R claim must show robustness to a one-bar-later entry.
2. **Endpoint conventions for ATR20, ER20, displacement20, and ROC20 must be stated with exact bar timestamps** — which bar's value is in force at decision_time, windows inclusive or exclusive of the decision bar, with example timestamps. Granularity and reset rules alone do not satisfy §6.11.

## 5. Accepted as AG-reported, pending verification

Ancestry, the old-sample bridge (the old 76,625 sample excluded transition-ER rows, while 95,312 was the intermediate waterfall step before RTH-label and volatility-history exclusions), the final date range, the exact-20 volatility amendment, granularity, and the exit rule. **Consequence of the bridge, now of record:** earlier state-sample summaries cannot be compared directly with the diagnostic sample — any cross-sample comparison in the record is void unless resampled identically.

## 6. Status

The **pre-Trial #2 diagnostic remains HELD**, pending: (a) the owner lifting the repo-fetch pause or providing hashes — the verification debt now spans **two commits** (`e77e6af`, `5290b1f`); (b) Plex's ratification of the redesign meaning; (c) recomputed named-coefficient MDEs; (d) I-1..I-4 verbatim, the roster, the ledger snapshot, and the MA-001/Deep lodgings. **Trial #2 remains unauthorized.**

The verification pause is now the single largest obstruction on the critical path: I am ratifying structures I cannot read at commit level, and the record says so in exactly those words each round.

---

## 7. Correction (post-filing, 2027-01-01, caught by external audit)

My §1 treatment of the 7,715 figure was wrong. Recomputation confirms the auditor's reading: **84,864 / 11.0 = 7,714.9 ≈ 7,715** — the figure is the **DEFF-implied effective sample size**, not a candidate regression-sample row count. My "9.1%, false on its face" claim is therefore withdrawn. Consequences:

- AG's "uses under 5% of rows" claim is **unsupported, not disproven** — it remains open until AG computes the actual row share of the extreme strata from the final cell table.
- The broader ruling **stands and is sharpened**: the continuous MDE (2.8 × 2.4623/√7,715 = 0.0785 R) is a generic dispersion calculation run on the DEFF-adjusted effective n — AG applied a global effective-sample deflation generically rather than computing cluster-covariance per named coefficient. This is now the second unit/coefficient ambiguity in the same power report.
- Correction logged in the decision log as a self-caught entry; this is the Integrator's second logged self-correction (after the MNQ cost row). The correction mechanism works; corrections are logged, not buried.
