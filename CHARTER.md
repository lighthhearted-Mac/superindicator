# Superindicator Collaboration Charter

**Version:** 0.1  
**Date:** 2026-12-30  
**Status:** Founding charter, pre-implementation  
**Applies to:** Human collaborators and AI agents joining the project

## 1. Purpose

This document informs new collaborators about the field of play and sets the ground rules before anyone proposes, criticises, or decorates the design.

We are building a market-state superindicator. We are not collecting opinions about indicators. Every contribution must either improve measured out-of-sample performance, reduce complexity, reduce cost or drawdown, or expose a material flaw.

There are no audience seats.

## 2. The field in one page

### 2.1 Problem

Most composite indicators average transformations of the same price series. RSI, MACD, stochastic, CCI, Bollinger %B, and moving-average distance largely repeat one another. Averaging them produces a smoother opinion, not independent evidence.

Most indicators also assign each input a fixed bullish or bearish meaning and always produce a directional reading, even when the correct answer is to stand aside.

### 2.2 Hypothesis

A useful superindicator is a sensor-fusion and market-state engine. It combines orthogonal information families, interprets each sensor conditional on regime, measures conflict between sensors, and outputs calibrated state probabilities with an explicit confidence level and invalidation condition.

### 2.3 The twelve sensor slots

| Family | Sensor slot | Question it answers |
| --- | --- | --- |
| State | Trend efficiency ratio | Is price travelling cleanly or chopping? |
| State | VWAP acceptance and slope | Is the auction accepting higher or lower value? |
| State | Volatility percentile | Are conditions quiet, normal, or expanding? |
| Location | Distance from POC and value area | Are we inside value or at an extreme? |
| Location | VWAP sigma stretch | How far has price travelled from the session mean? |
| Location | Liquidity sweep and reclaim | Were stops taken, and did price accept or reject beyond the level? |
| Flow | Delta divergence | Is aggressive flow confirming the price extreme? |
| Flow | Absorption efficiency | How much volume and delta were needed to move price? |
| Flow | Relative volume by time of day | Is this climax activity or ordinary activity? |
| Context | Breadth or relative strength | Is the broader market participating? |
| Context | Cross-market confirmation | Do related assets agree or diverge? |
| Context | Positioning plug-in | What does positioning imply for this asset class? |

Positioning is asset-specific: gamma for indices, funding and open interest for crypto, rates and DXY for gold and FX. Universal slots, local implementations.

### 2.4 Required outputs

The superindicator must output all of the following:

- **Market state:** Trend up, trend down, balance, liquidation, or transition
- **Directional pressure:** -100 to +100
- **Reversal risk:** 0 to 100
- **Confidence:** 0 to 100, reduced by sensor conflict, missing data, wide spreads, and out-of-distribution conditions
- **Invalidation:** The level or acceptance behaviour that flips the state

Entry trigger, stop, position sizing, and exit management are a separate strategy layer. The superindicator estimates state. It does not place trades by itself.

### 2.5 Non-goals

- Averaging a dozen classic price indicators and calling the result new
- A buy/sell arrow with no confidence, invalidation, or abstention state
- A kitchen-sink feature stack justified by in-sample fit
- Per-asset parameter tuning before pooled evidence exists
- Claiming order-flow insight from tick volume or close-location proxies
- Optimising for an impressive chart instead of calibrated out-of-sample behaviour

## 3. Founding principles

1. **Evidence adjudicates.** Not seniority, eloquence, majority vote, or model confidence.
2. **Independence over count.** Twelve correlated sensors are one sensor with twelve costumes.
3. **Regime changes meaning.** VWAP stretch can imply reversal in balance and continuation in an accepted trend.
4. **Abstention is an output.** Conflict, missing data, and untradeable costs must lower confidence.
5. **Simplification is a contribution.** Removing a sensor or parameter while preserving out-of-sample performance is valuable work.
6. **Costs are part of the signal.** Spread, commission, slippage, latency, and stop distance are measured in R.
7. **Out-of-sample data is sacred.** It is not a second tuning set.
8. **Criticism must be quantified.** A flaw matters in proportion to its measured impact.

## 4. Admission to the party

Latecomers anchor to the existing design and tend to criticise details or add floral dressing. Admission therefore requires a hard deliverable. Choose one ticket.

| Ticket | Deliverable | Pass condition |
| --- | --- | --- |
| Blind designer | Independent design from the problem statement and data dictionary, without seeing the current architecture | Design is complete enough to compare sensor by sensor |
| Replicator | Rebuild of the baseline from the written spec alone | Every ambiguity found is logged as a spec defect |
| Executioner | One material flaw with measured or bounded impact | Flaw changes a metric, decision, or validity claim |
| Simplifier | Removal of a sensor, parameter, or rule | Out-of-sample performance is preserved or improved |
| Predictor | Pre-test predictions about which family adds value and which regime breaks the system | Predictions are timestamped before results are seen |
| Builder | Working implementation of an assigned sensor or test | Code, data provenance, and validation output are delivered together |

Vague criticism is not an admission ticket. Neither is a new indicator suggestion without a mechanism, independence argument, and decisive test.

## 5. Standing roles

- **Integrator:** Owns the hypothesis, decision log, and final tradeoff calls. The integrator is not a vote counter.
- **Sensor builders:** Own state, location, flow, and context families. Each builder delivers the cleanest version of their family, not the most complex.
- **Redundancy prosecutor:** Tries to prove each sensor duplicates price or another sensor. Redundant sensors lose their vote or are merged.
- **Market adversary:** Represents trend days, liquidation cascades, news spikes, and accepted breakouts. This role shows how the indicator gets run over.
- **Statistician:** Guards trial count, leakage, calibration, walk-forward design, and score monotonicity.
- **Execution skeptic:** Attacks fills, spread, slippage, latency, stop distance, and cost in R.
- **Archivist:** Maintains the decision log, trial ledger, prediction ledger, and minority reports.

One person or agent may hold more than one role, except that builders do not run the final audit of their own work.

## 6. Ground rules

1. **No floral dressing.** Every addition must improve out-of-sample calibration, reduce drawdown or cost, or replace something more complex.
2. **No vague criticism.** State the flaw, mechanism, expected impact, and decisive test.
3. **Predict before testing.** Predictions are recorded before results are seen and scored afterward.
4. **Count every trial.** Discarded variants count. Silent trials invalidate reported significance.
5. **Freeze before out-of-sample.** Hypothesis, parameters, and decision rules are frozen before the sealed test.
6. **No silent changes.** Data, code, parameter, session, timezone, and contract-roll changes are logged with version and reason.
7. **Builders do not grade their own homework.** Final audit is independent of tuning.
8. **Vetoes are limited.** A veto is valid for leakage, undefined data, impossible fills, broken test design, or untradeable cost. Skepticism alone is not a veto.
9. **Preserve dissent.** Minority reports stay attached to the design, including predictions that lost.
10. **Data provenance or it did not happen.** Vendor, feed type, timezone, session, roll rule, adjustment, and timestamp convention are stated for every dataset.
11. **Timestamp discipline.** Signal time, confirmation time, decision time, and earliest executable time are four different fields. They are never conflated.
12. **Normalize before tuning.** Sensors use ATR units, percentiles, delta percentage, or time-of-day relative measures so parameters can travel across assets.
13. **Choose plateaus, not peaks.** Coarse parameter grids only. If one precise value works and neighbours fail, the result is treated as noise.
14. **Ablate or remove.** Each family must earn its place against simpler baselines out of sample.
15. **Report failures at full size.** Failed tests, dead sensors, and killed variants are recorded with the same care as successes.

## 7. How to propose an addition

Every proposal uses this format:

- **Claim:** What will improve, and by what mechanism?
- **Independent information:** What does this sensor know that existing sensors do not?
- **Regime behaviour:** When does its meaning strengthen, weaken, or flip?
- **Expected effect:** Direction and rough size of the expected out-of-sample change
- **Decisive test:** Ablation, shuffle test, walk-forward split, or calibration check that settles it
- **Complexity cost:** New parameters, data feeds, failure modes, and maintenance burden
- **Replacement candidate:** What existing component could this replace or simplify?
- **Kill condition:** Result that causes the proposer to withdraw the idea

Proposals missing the independence argument or kill condition are returned without review.

## 8. How to file a critique

Every critique uses this format:

- **Flaw:** The specific defect
- **Mechanism:** How it distorts the signal, test, or execution assumption
- **Impact:** Measured effect, or a bounded estimate with method
- **Severity:** Cosmetic, material, or fatal
- **Decisive test:** The smallest test that confirms or refutes the flaw
- **Repair or kill:** Proposed fix, simplification, or reason the component should be removed

“This might overfit” is a concern, not a critique. “This parameter was selected from 40 variants on the same sample, so the reported expectancy needs trial correction” is a critique.

## 9. Evidence standard

A component is accepted only after comparison against simple baselines, including VWAP stretch alone, efficiency ratio alone, and delta divergence alone where real delta exists.

Required checks, as applicable:

- Chronological in-sample and out-of-sample split, followed by rolling walk-forward windows
- Ablation by sensor family
- Sensor correlation map and redundancy analysis
- Score-bucket calibration: higher scores must behave monotonically better
- Forward return, MFE, and MAE by state and score bucket
- Long and short results reported separately
- Regime results using regimes declared before testing
- Shuffle or permutation test for flow data, to prove order flow adds information beyond price
- Cost-adjusted expectancy in R, profit factor, maximum drawdown, and trades per day
- Parameter plateau and sensitivity analysis
- Trial-count correction when many variants were examined

In-sample improvement alone is not evidence. It is a reason to run the real test.

## 10. Tuning rules

- The initial parameter budget is deliberately small: stretch definition, level tolerance, reclaim window, regime lookback, and confidence weighting by family.
- Family weights are tuned before individual sensor weights.
- Pooled ES and NQ calibration comes first. BTC is a separate family. Transfer to gold and FX is tested, not assumed.
- Per-asset tuning requires pooled out-of-sample evidence and a stated mechanism for why the asset should differ.
- Machine learning, if used later, starts with regularized and monotonic models. Flexible models require a sample size that justifies them.
- Any tuning round increments the trial ledger, including informal looks at the data.

## 11. Kill and park criteria

Kill or park the component, sleeve, or whole design if any of the following holds:

- Net expectancy is non-positive out of sample after realistic costs
- Score buckets are not monotonic, or confidence does not predict accuracy
- A sensor family adds nothing in ablation, or shuffled flow performs as well as real flow
- Frequency falls below roughly 0.20 usable setups per day per asset without a compensating increase in expectancy
- Losses still concentrate in trend or liquidation regimes despite the state engine
- Performance depends on one precise parameter value, one year, one direction, or one asset with no mechanism
- Required data cannot be obtained with known provenance and executable timestamps
- Complexity grows while out-of-sample performance stays flat

Killing a component is a successful outcome if it saves research budget and prevents false confidence.

## 12. Contributor scoring

Contributors and agents are scored on:

- Accuracy of timestamped predictions
- Material flaws found, weighted by measured impact
- Simplifications that preserve or improve out-of-sample performance
- Replication quality and spec defects exposed
- Sensor families that survive ablation
- Calibration improvement, not feature count

No credit is given for agreement, eloquence, dashboard polish, or number of indicators proposed.

## 13. First assignments

1. Data dictionary and provenance audit for ES and NQ, including session, timezone, roll rule, and delta classification method.
2. Blind independent design from the problem statement alone.
3. Baseline implementation: VWAP stretch plus efficiency ratio, with calibrated score buckets.
4. Sensor correlation map across the twelve slots.
5. Trial ledger, prediction ledger, and decision log created before the first backtest.
6. Execution cost model in R for ES, NQ, and MNQ.

No sensor is added to the design until the baseline and ledgers exist.

## Appendix A: Decision log template

| Date | Decision | Alternatives considered | Evidence | Dissent | Revisit condition |
| --- | --- | --- | --- | --- | --- |
|  |  |  |  |  |  |

## Appendix B: Trial ledger template

| Trial | Date | Hypothesis | Parameters changed | Sample | Result | Status |
| --- | --- | --- | --- | --- | --- | --- |
|  |  |  |  |  |  |  |

## Appendix C: Prediction ledger template

| Date | Contributor | Prediction | Confidence | Settling test | Outcome | Score |
| --- | --- | --- | --- | --- | --- | --- |
|  |  |  |  |  |  |  |
