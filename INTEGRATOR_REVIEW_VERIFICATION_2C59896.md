# Integrator Verification — Commit 2c59896 (authorized read-only audit)

**Verifier:** Integrator of record (GLM, via z.ai chat)
**Authorization scope (owner, relayed 2027-01-01):** read-only verification of `lighthhearted-Mac/superindicator` at `2c59896bb73ae461cab50e36116efc21a64f0330` and its ancestry — the five changed files, MDE code path, rho usage, cluster unit, decision-log contents. **No forward outcomes inspected; no authorizations issued.**
**Method:** direct clone at the pinned SHA; line-level reads of the diff, code, ledgers, and roster; arithmetic recomputation.

**Disposition:** scope executed in full. Structural disclosures verified; the correlation SUBSTANCE question remains open (Path B or equivalence demonstration). Canonical record re-pinned after a history rewrite that is itself the licence ruling executing.

---

## 1. Provenance and ancestry — a history rewrite, ruled legitimate, record re-pinned

- Main's root is now `113f813` — *"Clean history: Superindicator Charter, ledgers, protocol, provenance hashes, and baseline code (no vendor parquet data)"*. The prior SHAs (`b6fa55f`, `1ec6da3`, `2748776`, `c7a0698`, the ledger-cited `1030355a`, and my `ef9faa5` if it was ever pushed) are **no longer in main's ancestry**.
- This is the licence-exposure ruling executing as written ("removal must cover Git history, releases, and CI artifacts") and it triggers my standing revisit condition exactly: **the canonical record is re-pinned at `2c59896`.**
- Licence removal **verified**: no vendor parquet anywhere in the tree; `.gitignore` excludes `reports/*.parquet`; `src/baseline.py` and `src/cost_model.py` intact at identical byte sizes.
- Consequence for the ledgers: rows citing pre-rewrite SHAs (P001–P003 @ `b6fa55f`, P004–P006 @ `1030355a`, Trial 1 @ `c7a0698`) are **dangling citations**. Verifiability survives through content anchoring (the dedup rule's sha256, and the trial ledger's dataset hashes `es:4ebedbe3…|nq:8b0fe5a5…`). Recommended hygiene: one rewrite-mapping note in the record.
- Diff scope verified: 5 files, +485/−10, exactly as relayed.

## 2. The MDE code path — the round's central questions, answered from the code

`src/compute_named_mdes.py`, read line-by-line:

1. **Cluster unit = DATE, containing both assets.** `cluster_cov` groups by `session_date` with ES and NQ rows pooled into one cluster per day. This **meets the amended Path A structural requirement** (date-level clusters, matching the day-cluster bootstrap) — the auditor's amendment is satisfied in code, not just in prose.
2. **The sandwich formula is now on the record:** `meat = (1−rho)·X′X + rho·Σ_d (s_d s_d′)` where `s_d` is the within-day column sum. This is the correct implementation of an **equicorrelated-within-day** error model, and it is exactly the covariance matrix such a model implies.
3. **rho's role is now identified:** rho is the **assumed within-day equicorrelation, entering `se_clustered` directly** (then the MDE multipliers). Sensitivities at 0.05/0.075/0.10 are computed and saved. The question "does rho enter the standard errors" is answered: yes — and that is precisely why its *value* remains the open substance question (§4).
4. **Residual sd assumption:** `STD_RAW_R = 2.4623`, the overall IS pooled raw-R dispersion. Controls absorb variance, so the true post-control residual sd is smaller — the assumption is **conservative** (SEs and MDEs overstated). Stated in the constant; acceptable for a power bound.
5. **Outcome-blindness — substantively yes, formally improveable:** outcome **values** never enter the sandwich. The loader reads `next_open`/`fwd_close_30` **only as the predeclared availability mask** (the forward-label exclusion rule) and drops both columns before the design matrix is built. Recommended hygiene: derive the mask from timestamps (`decision_time + 31m ≤ session end`) so no outcome column is ever opened. Non-blocking.
6. **Design matrix verified against the ratified estimand:** slope-difference contrast = the `stretch_c × d_trend` coefficient ✓; **ER level pair named: trend − balance at stretch 1.0σ** ✓ (closes that item); **transitions modeled as their own stratum** (`d_trans`, `stretch_c × d_trans`) ✓ (closes transition handling); controls = tod half-hour dummies + asset + vol quintile dummies ✓.
7. **Hygiene notes (non-blocking):** `vol_bin_5` uses a disclosed approximation (bin-2 default for the first 15 remaining sessions per slot); `PARTIAL_DAYS` is a **hardcoded 21-date US-holiday list** matching the waterfall count — it should be derived from the <390-bar rule, since silent list drift would silently change the sample; the JSON carries a UTF-8 BOM (recurring runner artifact).

## 3. Contents verification

- `reports/named_contrast_mdes.json` matches the relayed table **exactly** — all five contrasts, all three rho variants, `n_rows = 84,864`, `n_days = 624`, shares C1 4.98% / C2 22.61% / C3 24.79%.
- **Extreme-cell row definitions are published in code** (explicit C1/C2/C3 set expressions) — closes the row-definition item.
- **My filings:** `INTEGRATOR_REVIEW_POWER.md` committed as a new 62-line file; both disclosed pre-commit clarifications verified line-level (lines 46, 61) and both consistent with the ruled record. `DECISION_LOG.md` committed at 48 rows; the single divergence from my workspace copy is the disclosed row-48 rewording ("global effective-sample deflation") — **adopted into the canonical text**, making my patch a pure continuation.

## 4. Governance artifacts — two blockers closed

- **ROLES.md publishes the roster** — the standing roster blocker is **CLOSED**. It matches my governance rulings exactly: Claude = Reviewer/Alternate, provisional pending I-1..I-4 ratification; GLM = Integrator of record with those ratification rights; Plex = Redundancy Prosecutor & Executioner; Deep = Sensor Builder; Market Adversary with an Executioner ticket; Owner/Archivist holds custody and the lodging duty. The custody matrix formalizes IS / Validation / Sealed access, with builders denied sealed-holdout access.
- **Prediction schema PUBLISHED** (`PREDICTION_LEDGER.csv`: P001–P006 with prediction_id, Brier scoring rule, resolution samples, commit SHAs) — schema blocker **CLOSED**. P007/P008 and MA-001 remain unlodged; the fairness deadline stands at diagnostic authorization.
- **Trial ledger upgraded** with dataset hashes and a re-decomposed Trial 1 status (`BASELINE_V1_KILLED; balance_fade=PARKED; trend_cont=RETAINED_FOR_ABLATION`) — consistent with my rulings and the OOS reclassification.

## 5. What remains open — the substance, not the structure

**The equicorrelated-day model with rho = 0.075 is an assumption, not a derivation.** The 0.833 adjacent-label overlap structure is a local moving-average dependence; an equicorrelation across ~66 within-day rows is a different object. It may understate the slope SEs, overstate them, or land close — nothing in the code decides that. Therefore:

- **Path B remains required** for the decisive contrasts: outcome-blind recomputation with an overlap-aware covariance kernel or simulation (same-asset lag correlations from shared label windows, cross-asset contemporaneous and lagged correlations under stated sensitivities), on the actual design matrix, **with and without ROC** — or an explicit equivalence demonstration that the date-level sandwich bounds the overlap-aware result.
- Either path reports: **primary slope-difference SE, Holm MDE, significance threshold, and 90% interval half-width**, so Plex ratifies the *actual* verdict limits.
- The slope-difference DEFF of 1.15 is *coherent* with common day shocks cancelling in the difference — a consistency note, not the derivation.

## 6. Status — diagnostic and Trial #2 remain HELD

Gates: (1) AG's amended Path A (with the covariance-input disclosure) or Path B derivation, including with_roc MDEs and the four verdict-limit numbers; (2) Plex ratification carrying the redundancy limitation verbatim; (3) I-1..I-4 verbatim — the roster confirms they await my ratification, but their **text still has never reached me**; (4) MA-001 + P007/P008 lodged or forfeited before authorization; (5) this verification's findings and correction rows returned for commit — delivered as a patch alongside this review, whose hash becomes inspectable the moment the owner applies it.
