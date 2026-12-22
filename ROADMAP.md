# CANIC FXBOT | Master Development Roadmap

> **Project:** CANIC FXBOT
> **Repository:** britsnico-commits/fxbot
> **Primary Market:** EUR/USD
> **Current Mode:** Experimental Forecasting and Paper Trading
> **Document Status:** Master Development Roadmap

---

## 1. PROJECT VISION

CANIC FXBOT is an automated EUR/USD forex forecasting,
paper-trading, and performance verification system.

The project aims to develop a reliable, transparent,
data-driven trading research platform capable of:

- Collecting live market data.
- Generating directional price forecasts.
- Applying predefined trading rules.
- Executing simulated trades.
- Recording trading outcomes.
- Independently verifying results.
- Measuring prediction accuracy.
- Evaluating simulated profitability.
- Identifying opportunities for model improvement.
- Presenting results through an accessible dashboard.

### Core Principles

1. Accuracy must be measured, not assumed.
2. Predictions and trading profitability must be evaluated separately.
3. Trading outcomes must be independently verifiable.
4. Historical records must remain auditable.
5. Model improvements must be supported by evidence.
6. Automated processes must be reliable and transparent.
7. Live trading must not begin without appropriate validation.

---

## 2. DEVELOPMENT STATUS DEFINITIONS

The following classifications apply throughout this roadmap.

### COMPLETED
Development work has been implemented.

### OPERATIONAL
A feature or workflow has demonstrated successful operation.

### VERIFIED
A specific result has supporting independent verification evidence.

### NEEDS RECHECK
A historical implementation or result requires confirmation
against the current repository or operational records.

### IN PROGRESS
Development or testing is underway.

### PLANNED
Approved or proposed development work that has not yet
been completed.

### FUTURE CONSIDERATION
Potential functionality requiring additional research,
validation, or approval.

---

# 3. DEVELOPMENT HISTORY

## PHASE 1: PROJECT FOUNDATION

**Status: COMPLETED**

### Objectives

Establish the technical foundation for an automated
forex forecasting and paper-trading system.

### Achievements

- [x] Established the CANIC FXBOT project.
- [x] Selected EUR/USD as the primary trading instrument.
- [x] Implemented Python-based project architecture.
- [x] Integrated Yahoo Finance market data.
- [x] Implemented CSV-based data storage.
- [x] Established GitHub repository.
- [x] Connected Streamlit dashboard.
- [x] Established automated workflow architecture.

### Primary Technologies

- Python
- GitHub
- GitHub Actions
- Streamlit
- Yahoo Finance
- yfinance
- Pandas
- CSV data storage

### Outcome

CANIC FXBOT established a working technical foundation
for automated market-data collection, forecasting,
paper trading, and reporting.

---

## PHASE 2: FORECASTING ENGINE

**Status: IMPLEMENTED**

### Objectives

Develop a forecasting system capable of generating
directional EUR/USD predictions.

### Achievements

- [x] Implemented directional forecasting.
- [x] Generated BUY and SELL signals.
- [x] Incorporated prediction probabilities.
- [x] Introduced the 45/55 signal rule.
- [x] Incorporated an ADX-based market filter.
- [x] Established automated prediction recording.
- [x] Connected prediction results to the dashboard.

### Trading Signal Rules

The project uses a probability-based decision framework.

The 45/55 rule and ADX filter determine whether
the system considers a trading signal acceptable.

The exact current implementation must be checked
against the trading engine before treating these
rules as fully validated.

### Outcome

The forecasting engine became capable of generating
structured directional predictions.

### Important Limitation

Generating forecasts does not establish that the
model has a statistically significant predictive edge.

Further testing is required.

---

## PHASE 3: AUTOMATED PAPER TRADING

**Status: IMPLEMENTED**

### Objectives

Create a simulated trading environment that evaluates
forecast signals against predefined trading rules.

### Achievements

- [x] Implemented automated paper trading.
- [x] Established a one-trade-per-day constraint.
- [x] Introduced trade entry recording.
- [x] Implemented trade settlement calculations.
- [x] Established simulated profit/loss tracking.
- [x] Integrated trading history with the dashboard.
- [x] Incorporated intended weekend-trading restrictions.

### Documented Trading Parameters

| Parameter | Value |
|---|---|
| Instrument | EUR/USD |
| Trading mode | Paper trading |
| Maximum trades | 1 per day |
| Settlement period | 20 hours |
| Assumed spread | 2 pips |
| Winning payout assumption | 85% |
| Signal framework | 45/55 rule |
| Market filter | ADX |
| Weekend trading | Intended to be excluded |

### Outcome

CANIC FXBOT gained the ability to evaluate forecasts
through simulated trading outcomes.

### Important Limitation

Paper-trading results are not equivalent to actual
broker execution.

Spread, slippage, liquidity, and execution conditions
may differ in live markets.

---

## PHASE 4: AUTOMATION AND SCHEDULING

**Status: OPERATIONAL**

### Objectives

Reduce dependence on manual execution and establish
consistent automated processing.

### Achievements

- [x] Implemented GitHub Actions workflows.
- [x] Established automated market-data collection.
- [x] Established automated daily model execution.
- [x] Integrated external scheduling.
- [x] Moved recurring triggers away from native
      GitHub scheduling.
- [x] Configured cron-job.org triggers.
- [x] Disabled temporary diagnostic scheduling
      after testing.

### Documented Scheduling

**Live Price Collector**

- Trigger interval: Every 15 minutes.
- Scheduling provider: cron-job.org.

**Daily Model**

- Scheduled time: 04:05 SAST.
- Scheduling provider: cron-job.org.

### Outcome

CANIC FXBOT established automated processing
for market-data collection and model execution.

### Remaining Verification

- [ ] Confirm current trigger configuration.
- [ ] Confirm successful workflow execution frequency.
- [ ] Implement or verify failure notifications.
- [ ] Confirm retry and recovery procedures.
- [ ] Confirm timezone handling.
- [ ] Monitor missed or duplicate executions.

---

## PHASE 5: PREDICTION AUDITING

**Status: IMPLEMENTED**

### Objectives

Measure whether recorded predictions correctly
anticipated subsequent market direction.

### Achievements

- [x] Implemented prediction audit records.
- [x] Recorded predicted direction.
- [x] Recorded actual market direction.
- [x] Introduced prediction correctness indicators.
- [x] Recorded prediction confidence.
- [x] Incorporated prediction audit results
      into the dashboard.

### Important Distinction

Prediction accuracy and trade profitability
are separate performance measures.

A prediction can correctly identify market direction
without necessarily producing a profitable trade.

Similarly, trade outcomes depend on settlement rules,
cost assumptions, and price movement.

### Outcome

CANIC FXBOT gained a structured mechanism for
evaluating directional forecasts.

### Future Improvements

- [ ] Confirm consistent prediction horizons.
- [ ] Prevent look-ahead bias.
- [ ] Verify prediction timestamps.
- [ ] Verify market-price timestamps.
- [ ] Record missing or invalid outcomes.
- [ ] Introduce reproducible accuracy calculations.

---

## PHASE 6: INDEPENDENT TRADE VERIFICATION

**Status: OPERATIONAL**

### Objectives

Create an independent verification mechanism
to validate simulated trading results.

### Achievements

- [x] Integrated independent verification into live.yml.
- [x] Established verification records.
- [x] Introduced VERIFIED and PENDING statuses.
- [x] Implemented discrepancy monitoring.
- [x] Completed a reported successful verification test.

### Recorded Verification Milestone

**GitHub Actions Workflow: #648**

Reported results:

| Metric | Result |
|---|---|
| Verification records | 6 |
| VERIFIED | 2 |
| PENDING | 4 |
| Discrepancies | 0 |

These figures represent a historical test snapshot,
not the current total number of verified trades.

### First Independently Verified Paper Trade

**Trade:** 7

**Direction:** BUY

**Verified Result:** +$12.75

### Milestone Achievement

CANIC FXBOT demonstrated that a simulated trading
result could be independently checked against
its recorded outcome.

### Important Limitation

One verified profitable trade does not establish
consistent profitability.

The verification mechanism must continue operating
across future trades and market conditions.

### Remaining Work

- [ ] Confirm verification of every settled trade.
- [ ] Detect missing verification records.
- [ ] Detect mismatched settlement values.
- [ ] Establish discrepancy alerts.
- [ ] Preserve verification evidence.
- [ ] Link verification records to source data.
- [ ] Verify that historical results remain unchanged.

---

## PHASE 7: STREAMLIT DASHBOARD

**Status: COMPLETED**

### Objectives

Create an accessible interface for monitoring
forecasting and paper-trading activity.

### Achievements

- [x] Created Streamlit dashboard.
- [x] Integrated live market-price display.
- [x] Displayed current trading signals.
- [x] Displayed open positions.
- [x] Displayed simulated account performance.
- [x] Displayed prediction audit information.
- [x] Integrated trading history.
- [x] Introduced performance indicators.
- [x] Added light and dark display modes.

### Primary File

app.py

### Outcome

CANIC FXBOT gained a central monitoring interface
for predictions, simulated trades, and performance.

---

## PHASE 8: RESPONSIVE DASHBOARD IMPROVEMENTS

**Status: COMPLETED**

### Objectives

Improve readability, presentation, and usability
across desktop and mobile devices.

### Achievements

- [x] Improved responsive dashboard layouts.
- [x] Refined desktop presentation.
- [x] Improved mobile-browser presentation.
- [x] Improved coloured performance cards.
- [x] Optimised trade-history presentation.
- [x] Reduced excessive spacing.
- [x] Improved dashboard section alignment.
- [x] Refined forecast-versus-trade explanations.
- [x] Improved performance reporting clarity.
- [x] Applied cosmetic controls to selected
      Streamlit navigation elements.
- [x] Received user confirmation that the
      revised dashboard looked good.

### Security Clarification

Hiding Streamlit navigation or GitHub links
does not make the underlying repository private.

The repository remains publicly accessible
while configured as public on GitHub.

### Outcome

The dashboard achieved a more polished and
accessible presentation.

### Remaining Validation

- [ ] Test multiple mobile screen sizes.
- [ ] Test desktop browser compatibility.
- [ ] Check for text overflow.
- [ ] Verify dark-mode contrast.
- [ ] Verify layout after Streamlit updates.
- [ ] Confirm responsive behavior after future changes.

---

# 4. MAJOR PROJECT ACHIEVEMENTS

The following milestones represent significant
progress in CANIC FXBOT development.

## Achievement 1: Automated Forecast Generation

Implemented a system capable of generating
structured EUR/USD directional forecasts.

**Status: IMPLEMENTED**

## Achievement 2: Automated Paper Trading

Established automated simulated trading
using predefined trading parameters.

**Status: IMPLEMENTED**

## Achievement 3: External Workflow Scheduling

Established automated workflow triggering
through cron-job.org.

**Status: OPERATIONAL**

## Achievement 4: Prediction Auditing

Implemented recorded comparisons between
predicted and actual market direction.

**Status: IMPLEMENTED**

## Achievement 5: Independent Trade Verification

Reported successful independent verification
of simulated trading results.

**Status: OPERATIONAL**

## Achievement 6: Verified Profitable Paper Trade

Recorded Trade 7 as an independently verified
BUY trade with a +$12.75 result.

**Status: VERIFIED FOR THE REPORTED TRADE**

## Achievement 7: Responsive Performance Dashboard

Improved dashboard readability and presentation
across desktop and mobile layouts.

**Status: COMPLETED**

---

# 5. CURRENT DEVELOPMENT PRIORITIES

## PRIORITY 1: DATA INTEGRITY AND AUDITABILITY

**Status: PLANNED**

### Objective

Ensure that every forecast, simulated trade,
settlement, and verification result can be traced
to its original data.

### Tasks

- [ ] Establish consistent data schemas.
- [ ] Introduce unique prediction identifiers.
- [ ] Introduce unique trade identifiers.
- [ ] Verify timestamps across all records.
- [ ] Detect duplicate predictions.
- [ ] Detect duplicate trades.
- [ ] Detect missing market prices.
- [ ] Identify stale market data.
- [ ] Reconcile every settled trade.
- [ ] Flag verification discrepancies.
- [ ] Establish recovery procedures.

### Success Criteria

Every settled trade must be traceable to:

1. Original market data.
2. Generated prediction.
3. Trading signal.
4. Trade entry.
5. Settlement price.
6. Simulated profit or loss.
7. Independent verification result.

---

## PRIORITY 2: PREDICTION PERFORMANCE ANALYSIS

**Status: PLANNED**

### Objective

Determine whether the forecasting model
demonstrates measurable predictive value.

### Tasks

- [ ] Measure directional accuracy.
- [ ] Track prediction sample sizes.
- [ ] Evaluate confidence levels.
- [ ] Analyse performance by market conditions.
- [ ] Compare performance against simple baselines.
- [ ] Introduce chronological testing.
- [ ] Implement walk-forward validation.
- [ ] Prevent look-ahead bias.
- [ ] Track changes in performance over time.

### Success Criteria

Model performance must be reproducible,
measurable, and supported by recorded data.

---

## PRIORITY 3: PAPER-TRADING PERFORMANCE

**Status: PLANNED**

### Objective

Evaluate whether the trading strategy
produces consistent simulated profitability.

### Tasks

- [ ] Track total simulated profit/loss.
- [ ] Measure win rate.
- [ ] Measure average winning trade.
- [ ] Measure average losing trade.
- [ ] Track maximum drawdown.
- [ ] Measure losing streaks.
- [ ] Analyse profitability by signal confidence.
- [ ] Evaluate trading costs.
- [ ] Compare performance across market conditions.
- [ ] Evaluate alternative trading parameters.

### Success Criteria

Trading performance must be assessed using
a sufficiently representative sample rather
than isolated profitable trades.

---

## PRIORITY 4: SYSTEM RELIABILITY

**Status: PLANNED**

### Objective

Improve operational stability and reduce
the risk of undetected automation failures.

### Tasks

- [ ] Monitor workflow execution.
- [ ] Detect failed scheduled runs.
- [ ] Introduce failure alerts.
- [ ] Detect stale market data.
- [ ] Verify settlement timing.
- [ ] Verify weekend restrictions.
- [ ] Establish automated calculation tests.
- [ ] Document recovery procedures.
- [ ] Track software dependency changes.

### Success Criteria

Operational failures should be detectable,
investigable, and recoverable without
compromising historical records.

---

## PRIORITY 5: DASHBOARD ENHANCEMENTS

**Status: PLANNED**

### Objective

Improve the dashboard's usefulness as
a performance monitoring and research tool.

### Proposed Features

- [ ] Verification status summary.
- [ ] Last successful workflow update.
- [ ] Data freshness indicators.
- [ ] Historical performance charts.
- [ ] Prediction accuracy trends.
- [ ] Profit/loss trends.
- [ ] Drawdown visualisation.
- [ ] Model performance comparisons.
- [ ] Improved audit-history filtering.
- [ ] Clearer discrepancy reporting.

### Success Criteria

The dashboard should communicate both
system performance and system limitations
without misleading users.

---

# 6. LONG-TERM DEVELOPMENT ROADMAP

## PHASE 9: MODEL OPTIMISATION

**Status: FUTURE CONSIDERATION**

### Objectives

Investigate improvements to forecasting
accuracy and model reliability.

### Proposed Development

- [ ] Evaluate alternative model configurations.
- [ ] Compare technical indicators.
- [ ] Investigate market-regime detection.
- [ ] Evaluate volatility-sensitive filtering.
- [ ] Test alternative prediction horizons.
- [ ] Analyse confidence calibration.
- [ ] Compare candidate models.
- [ ] Validate improvements out of sample.

### Important Requirement

No model improvement should be considered
successful solely because it improves
historical backtest results.

---

## PHASE 10: EXTENDED FORWARD VALIDATION

**Status: FUTURE CONSIDERATION**

### Objectives

Evaluate the strategy through sustained
forward paper trading.

### Proposed Development

- [ ] Establish a formal evaluation period.
- [ ] Freeze strategy rules during evaluation.
- [ ] Record all eligible trading signals.
- [ ] Record skipped trades.
- [ ] Record all simulated outcomes.
- [ ] Independently verify settlements.
- [ ] Measure drawdowns and losing streaks.
- [ ] Evaluate operational reliability.
- [ ] Publish a reproducible performance report.

### Success Criteria

Demonstrate measurable performance across
a sufficiently representative period
without retroactively changing the rules.

---

## PHASE 11: LIVE-TRADING READINESS ASSESSMENT

**Status: FUTURE CONSIDERATION**

### Objective

Determine whether the project should
ever progress beyond paper trading.

### Required Considerations

- [ ] Independent performance validation.
- [ ] Risk-management assessment.
- [ ] Broker execution assessment.
- [ ] Spread and slippage evaluation.
- [ ] Regulatory and compliance review.
- [ ] Capital exposure limits.
- [ ] Maximum loss thresholds.
- [ ] Emergency shutdown procedures.
- [ ] Operational security review.
- [ ] Formal go/no-go decision.

### Important Note

Live trading is not currently an approved
development milestone.

Any future decision must be supported by
appropriate evidence and risk assessment.

---

# 7. KNOWN LIMITATIONS AND RISKS

## Forecasting Risk

Historical accuracy does not guarantee
future predictive performance.

## Market Data Risk

Missing, delayed, or revised market data
may affect predictions and settlements.

## Simulation Risk

Paper-trading results may differ materially
from live broker execution.

## Statistical Risk

Small samples can produce misleading
accuracy and profitability figures.

## Automation Risk

External scheduling and workflow failures
may interrupt data collection or processing.

## Model Risk

Overfitting and look-ahead bias can produce
unrealistically favourable historical results.

## Security Risk

Public GitHub repositories must not contain
private credentials, API keys, or secrets.

## Reporting Risk

Prediction correctness must not be presented
as equivalent to profitable trading.

---

# 8. DEVELOPMENT GOVERNANCE

Every future development milestone should
include the following information.

### Milestone Name

A clear description of the improvement.

### Development Status

PLANNED / IN PROGRESS / COMPLETED /
OPERATIONAL / VERIFIED

### Files Modified

Identify the affected source files.

### Purpose

Explain why the change was necessary.

### Expected Improvement

Describe the intended benefit.

### Testing

Record the tests performed.

### Verification

Identify independent evidence where available.

### Known Limitations

Document unresolved problems.

### Next Actions

Identify remaining work.

---

# 9. IMMEDIATE NEXT STEPS

- [ ] Commit ROADMAP.md to the repository.
- [ ] Review historical milestones against current code.
- [ ] Confirm the latest automation configuration.
- [ ] Link independent verification evidence.
- [ ] Confirm current dashboard deployment.
- [ ] Begin data-integrity improvements.
- [ ] Strengthen automated reconciliation.
- [ ] Expand performance reporting.
- [ ] Establish measurable model evaluation criteria.

---

# 10. PROJECT SUCCESS DEFINITION

CANIC FXBOT should not be considered successful
simply because it generates forecasts or records
profitable simulated trades.

Long-term success requires:

1. Reliable automated operation.
2. Accurate and consistent recordkeeping.
3. Independently verifiable outcomes.
4. Transparent performance measurement.
5. Statistically meaningful model evaluation.
6. Controlled and documented development.
7. Honest reporting of limitations.
8. Evidence-based improvement decisions.

The ultimate objective is to develop a system
whose performance can be measured, reproduced,
challenged, and improved using reliable evidence.

---

# 11. ROADMAP MAINTENANCE

This document serves as the central development
roadmap for CANIC FXBOT.

Future milestones should be added as development
progresses.

Completed milestones should retain their
historical context.

Verified results should include supporting
evidence wherever possible.

Changes to trading rules or evaluation methods
should be documented before their results
are compared with earlier performance.

---

**CANIC FXBOT**

*Automated Forex Forecasting, Paper Trading,
Independent Verification and Performance Research.*

**Project Status: ACTIVE DEVELOPMENT**

**Current Focus: Data Integrity, Independent
Verification and Measurable Performance Improvement**

---

## Disclaimer

CANIC FXBOT is an experimental forecasting
and paper-trading research project.

Simulated performance does not guarantee
future trading results.

Nothing in this roadmap constitutes
financial or investment advice.
