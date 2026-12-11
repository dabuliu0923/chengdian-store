# Cash-Flow Modeling Reference

## Unified Event Model

```js
{
  id: "EVT-0001",
  date: "2026-09-07",
  type: "inflow", // inflow | outflow | financing
  party: "示例客户",
  amount: 1000000,
  probability: 0.85,
  source: "应收账款明细.xlsx:row 12",
  scenario: "base"
}
```

## Receivables Aging Buckets

Split receivables into collection events by aging bucket. Example probabilities:

| Aging bucket | Collection probability |
|---|---:|
| Current | 95% |
| 1-30 days | 85% |
| 31-60 days | 65% |
| 61-90 days | 45% |
| 90+ days | 30% |

Use actual contract terms or historical collection data when available.

## Payables Due Buckets

Split payables into payment events by contractual due date or due bucket. Do not apply collection probabilities to payables unless modeling payment delay explicitly.

## Forecast Formulas

```text
expectedInflow(week)  = Σ(event.amount × event.probability × scenarioFactor)
expectedOutflow(week) = Σ(event.amount × paymentCertainty × scenarioFactor)
closingCash(week)     = openingCash + expectedInflow(week) - expectedOutflow(week)
nextOpeningCash       = closingCash(week)
fundingGap            = max(0, safetyLine - minimumClosingCash)
```

## Probability Precedence

```text
event probability > party-level probability > default probability
```

## Scenario Factors

| Scenario | Inflow factor | Outflow factor |
|---|---:|---:|
| Optimistic | +10% | -5% |
| Base | 0% | 0% |
| Cautious | -20% | +10% |

Adjust factors to business reality and document them.

## Embedded Test Case

Use a small deterministic dataset with known outputs:

- Opening cash: 1000
- Week 1 inflow: 500, outflow: 220 → closing 1280
- Week 2 inflow: 300, outflow: 870 → closing 710
- Week 3 inflow: 200, outflow: 480 → closing 430
- Safety line: 500
- Expected first alert: Week 3
- Expected funding gap: 70

The test module must display expected values, actual values, and pass/fail.
