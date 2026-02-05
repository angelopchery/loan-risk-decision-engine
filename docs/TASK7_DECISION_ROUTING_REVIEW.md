# Task 7: Final Decision Routing - Implementation Review

## Overview

The Final Decision Routing module orchestrates the complete decision logic by combining policy results, risk bands, exposure bands, and confidence scores to produce final decisions: **APPROVE**, **REFER**, **REJECT**, or **ESCALATE**.

## Decision Types

| Decision | Requires Review | Description |
|----------|----------------|-------------|
| **APPROVE** | No | Application approved automatically. Proceed to underwriting and funding. |
| **REFER** | Yes | Application referred for manual review. Underwriter will review and make final decision. |
| **REJECT** | No | Application rejected. Notify applicant of rejection and reasons. |
| **ESCALATE** | Yes | Application escalated to senior underwriter. Senior underwriter will review and make final decision. |

## Routing Rules (Priority Order)

Rules are evaluated in order; the first match determines the final decision.

| Rule | Decision | Condition | Notes |
|------|----------|-----------|-------|
| 1 | **REJECT** | Policy REJECT | Hard policy constraint overrides everything |
| 2 | **ESCALATE** | VERY_HIGH risk + HIGH/VERY_HIGH exposure | Highest risk with large exposure → senior underwriter |
| 3 | **REJECT** | VERY_HIGH risk (any exposure) | Unacceptable risk level |
| 4 | **REFER** | HIGH risk + HIGH/VERY_HIGH exposure | High risk with large exposure needs manual review |
| 5 | **REFER** | HIGH risk (any exposure) | High risk needs manual review |
| 6 | **REFER** | MEDIUM risk (any exposure) | Medium risk is case-by-case |
| 7 | **REFER** | Low confidence + HIGH/VERY_HIGH exposure | Uncertain model + large exposure = manual review |
| 8 | **REFER** | Low confidence + MEDIUM risk | Uncertain model + medium risk = manual review |
| 9 | **APPROVE** | Approvable risk + Approvable exposure + High confidence | Meets all criteria for automatic approval |
| 10 | **REFER** | Default (no match above) | Conservative default routing |

## Decision Matrix

**Risk × Exposure matrix** (assuming HIGH confidence, policy passed):

| Risk \ Exposure | VERY_LOW | LOW | MEDIUM | HIGH | VERY_HIGH |
|-----------------|----------|-----|--------|------|-----------|
| **VERY_LOW** | APPROVE | APPROVE | APPROVE | REFER | REFER |
| **LOW** | APPROVE | APPROVE | APPROVE | REFER | REFER |
| **MEDIUM** | REFER | REFER | REFER | REFER | REFER |
| **HIGH** | REFER | REFER | REFER | REFER | REFER |
| **VERY_HIGH** | REJECT | REJECT | REJECT | ESCALATE | ESCALATE |

**Decision Distribution:**
- **APPROVE**: 6/25 (24.0%)
- **REFER**: 14/25 (56.0%)
- **REJECT**: 3/25 (12.0%)
- **ESCALATE**: 2/25 (8.0%)

## Approval Criteria

### APPROVE requires:
- **Risk band**: VERY_LOW or LOW
- **Exposure band**: VERY_LOW, LOW, or MEDIUM
- **Confidence band**: HIGH or VERY_HIGH
- **Policy**: Must PASS

### REFER occurs when:
- **Risk band**: MEDIUM or HIGH
- **OR**: Low confidence + (HIGH/VERY_HIGH exposure OR MEDIUM risk)
- **Policy REFER** continues to model-based routing

### REJECT occurs when:
- **Risk band**: VERY_HIGH
- **OR**: Policy REJECT (hard constraint)

### ESCALATE occurs when:
- **Risk band**: VERY_HIGH + Exposure band: HIGH or VERY_HIGH

### Default behavior:
- If no rules match: **REFER** (conservative)

## Confidence Impact

Confidence affects routing by creating additional safeguards:

**Example 1**: LOW risk + MEDIUM exposure
- VERY_HIGH/HIGH confidence → **APPROVE**
- MEDIUM/LOW/VERY_LOW confidence → **REFER** (Rule 10: conservative default)

**Example 2**: HIGH risk + LOW exposure
- ANY confidence → **REFER** (Rule 5: HIGH risk always triggers refer)

## Policy Override Behavior

Policy rules are **HARD CONSTRAINTS**:

1. **Policy REJECT**: Immediately REJECT, regardless of model assessment
   - Example: Excellent credit score but fails age requirement → REJECT

2. **Policy REFER**: Continues to model-based routing
   - Example: Poor profile with policy REFER → Escalates (due to VERY_HIGH risk + HIGH exposure)

3. **Policy PASS**: Normal model-based routing
   - Example: All criteria met → APPROVE

## Realistic Scenarios

### Scenario 1: Strong Candidate - Auto Approve
- **Profile**: Excellent credit, low DTI, moderate loan
- **Risk**: LOW (PD=5%)
- **Exposure**: MEDIUM
- **Confidence**: VERY_HIGH (90%)
- **Decision**: **APPROVE**
- **Reason**: Meets all auto-approval criteria

### Scenario 2: High Risk, Low Exposure - Refer
- **Profile**: Fair credit, high DTI, small loan
- **Risk**: HIGH (PD=18%)
- **Exposure**: LOW
- **Confidence**: HIGH (64%)
- **Decision**: **REFER**
- **Reason**: HIGH risk requires manual review

### Scenario 3: Very High Risk + High Exposure - Escalate
- **Profile**: Poor credit, very high DTI, large loan
- **Risk**: VERY_HIGH (PD=32%)
- **Exposure**: VERY_HIGH
- **Confidence**: MEDIUM (36%)
- **Decision**: **ESCALATE**
- **Reason**: Highest risk with large exposure → senior underwriter

### Scenario 4: Medium Risk - Refer
- **Profile**: Good credit, moderate DTI, moderate loan
- **Risk**: MEDIUM (PD=9%)
- **Exposure**: MEDIUM
- **Confidence**: HIGH (82%)
- **Decision**: **REFER**
- **Reason**: MEDIUM risk is case-by-case review

### Scenario 5: Low Confidence + High Exposure - Refer
- **Profile**: Model uncertain, large loan
- **Risk**: MEDIUM (PD=40%)
- **Exposure**: HIGH
- **Confidence**: LOW (20%)
- **Decision**: **REFER**
- **Reason**: MEDIUM risk triggers refer

### Scenario 6: Policy Violation - Reject
- **Profile**: Good credit but fails policy (e.g., age requirement)
- **Risk**: VERY_LOW (PD=2%)
- **Exposure**: VERY_LOW
- **Confidence**: VERY_HIGH (96%)
- **Decision**: **REJECT**
- **Reason**: Policy REJECT overrides model

## Key Design Principles

1. **Policy First**: Policy rules are hard constraints that override model assessment
2. **Conservative Default**: When uncertain, default to REFER (manual review)
3. **Risk-Driven**: Risk band is the primary decision driver
4. **Exposure-Aware**: High exposure can escalate decisions (e.g., VERY_HIGH risk + HIGH exposure → ESCALATE)
5. **Confidence-Guarded**: Low confidence adds manual review safeguards

## Files

- **`engine/decision.py`** (engine/decision.py:1-425) - Core routing implementation
- **`tests/test_decision_routing_detailed.py`** - Comprehensive test suite

## Test Results

**All 7 test parts PASSED:**
- ✓ Decision type definitions
- ✓ Routing rules priority order
- ✓ Decision matrix (25 combinations tested)
- ✓ Confidence impact on routing
- ✓ Policy override scenarios
- ✓ 6 realistic end-to-end scenarios
- ✓ Approval criteria summary

**All scenarios matched expected decisions.**

## Status

**READY FOR REVIEW** - Implementation complete and tested. The routing logic correctly implements the "rule-first, model-second" approach with proper policy overrides, conservative defaults, and clear escalation paths.
