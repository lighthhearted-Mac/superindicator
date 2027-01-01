# Integrator Review — Correlation Assumption Audit (2c59896 power report)

**Reviewer:** Integrator of record (GLM, via z.ai chat)
**Record under review:** audit of the `2c59896` power report's correlation assumptions (relayed 2027-01-01)
**Method:** arithmetic verified; adjudication per item; one amendment to my own prior ruling.

**Disposition:** correlation critique ACCEPTED (derivation demanded, two resolution paths) · verdict-limitation language adopted into Plex's ratification · my with_roc ruling AMENDED (self-correction) · five smaller specification items accepted · diagnostic and Trial #2 remain HELD.

> **Post-filing amendment (2027-01-01, author-approved):** §1's Path A is amended per the external audit — an asset-date cluster sandwich subsumes same-asset overlap within each asset-day but **not** same-date ES/NQ dependence, so Path A requires **date-level clusters containing both assets**, matching the diagnostic's day-cluster bootstrap, plus the covariance-input disclosure requirements. See `INTEGRATOR_REVIEW_VERIFICATION_2C59896.md` and DECISION_LOG rows 59–60; the verification found the committed code already clusters at date level.

---

## 1. The correlation problem — verified and accepted

**Mechanics confirmed:** adjacent state-sample rows are 5 minutes apart; each carries a 30-minute label window `[ts+1m, ts+31m]`. Two adjacent windows share 25 of 30 minutes. Under equal-variance independent increments, the label correlation is 25/30 = **0.833**, declining by lag until the windows separate. Same-time ES and NQ labels additionally share market movement. Residualization on controls reduces this, but not plausibly to an exchangeable **0.075**.

**What must now be stated or recomputed — AG's obligation:**

1. **Cluster unit:** date or asset-date.
2. **The exact cluster-sandwich formula** behind `se_clustered`.
3. **The meaning and source of rho:** residual correlation, feature correlation, or another quantity entirely.
4. **Why overlap-induced moving-average dependence is absent** — or recompute.

**Two resolution paths, both acceptable:**

- **Path A:** if `se_clustered` is a **full asset-date cluster sandwich**, the intra-day dependence — including the 0.833 adjacent-label correlation — is *subsumed* by wide clusters, and the reported SEs stand. AG must then demonstrate the formula explicitly and redefine or remove rho, whose role in the MDE multipliers is nil (verified last round: the multipliers are pure alpha-allocation × `se_clustered`).
- **Path B:** if the sandwich does not subsume the overlap structure, the MDEs are recomputed **outcome-blind** with an overlap-aware covariance kernel or simulation: same-asset lag correlations from shared label windows, cross-asset contemporaneous and lagged correlations under stated sensitivities, on the actual feature design matrix.

**The DEFF gap makes this mandatory, not cosmetic:** the earlier asserted DEFF 11.0 (for means) is exactly what 30-minute labels on a 5-minute grid imply for information loss, while the reported contrast DEFFs are 1.15–2.07 (for slopes). Both can be true — slope identification comes from feature covariance, which error autocorrelation erodes less — but the derivation must be shown, coefficient by coefficient. "Asserted" no longer meets the record standard.

## 2. Verdict-limitation language — adopted into Plex's ratification

At the reported primary SE of 0.039 R/σ (verified last round):

- Holm rank-1 **significance** requires |estimate| ≥ 2.394 × 0.039 ≈ **0.093 R/σ**;
- 80%-power MDE ≈ **0.126 R/σ**;
- 90% interval half-width ≈ **0.064 R/σ**.

Therefore: **Redundant is unreachable** (the interval cannot fit inside ±0.05), and **Distinct is possible only for a large slope difference.** If overlap-aware standard errors are larger, distinct becomes harder and redundant remains impossible.

**Plex ratifies the estimand meaning WITH this limitation explicit:** *this diagnostic can detect a large gradient difference or estimate it imprecisely; it cannot certify redundancy at the stated threshold.* That is the estimation-first predeclaration, now stated in the words Plex must sign.

## 3. Amendment to my own prior ruling — with_roc

The auditor is right and I was too permissive: I accepted the with_roc deferral into the diagnostic run, but the ratified republication spec says "model **with and without ROC**," and ROC20 is a predeclared **feature** — computable outcome-blind before authorization. Deferring it into the run contradicts the spec and partially defeats its purpose (knowing the run's power before starting it). **Amended: with_roc MDEs are owed BEFORE authorization.** My prior conditional acceptance (first output of the run) is superseded. Logged as the Integrator's third self-correction.

## 4. Smaller specification items — all accepted

1. **Cell-share row definitions:** C1 = 4.98% closes the numerical claim only with its row definition published; C2 (22.61%) and C3 (24.79%) need the same definition.
2. **ER level difference:** the pair is named — **trend minus balance at stretch 1.0σ** (matching the primary's direction) — and **transition handling** is stated (whether transition-state rows are in the sample and how they enter the strata).
3. **Interaction-scale reconciliation:** the 0.0277 R interaction MDE must be reconciled with the primary slope-difference MDE via the stretch and ER standard deviations and the strata mean separation — a coherence check across parameterizations.
4. **Endpoints at formula level:** one interval example is insufficient; ATR20, ER20, displacement20, and ROC20 each need formula-level first and last bar timestamps.
5. **Latency sample statement:** the one-bar latency sensitivity's exit-bar rule (start ≤ 15:55 ET) drops the 15:25 decision rows on the 5-minute grid — state whether the sensitivity uses that reduced sample.

## 5. Status

**Diagnostic and Trial #2 remain HELD.** Blockers: Plex ratification (now with the limitation language above); I-1..I-4 verbatim; MA-001 lodging; Deep P007/P008 lodging; and my commit-level verification of `2c59896` — **owner fetch authorization, fourth request.** The authorization remains the single action that closes verification of `5290b1f`, `2c59896`, the filing diffs, the ledger snapshot, and the lodgings simultaneously.
