# Customer Churn & Retention

## Executive summary

- **Problem:** A subscription business needs a transparent way to prioritize customers for a retention pilot.
- **Finding:** 28.2% of the high-risk tier churned within 30 days (79 of 280), compared with 3.5% of the low-risk tier (60 of 1,701) in the simulated dataset.
- **Recommendation:** Test a support or onboarding intervention with a randomized holdout in the high-risk tier. Saving 10% of that tier's lost monthly subscription fees would preserve about $456 in monthly run-rate from the observed customers, before outreach costs.

## Cleaning and metric definitions

Processed 3,159 synthetic customer snapshots. Removed 14 exact duplicates, rejected 7 invalid cancellation flags, and standardized 97 retained rows. The final data contains 3,138 unique customers with one observation per customer.

SQL assigns one signal each for tenure of three months or less, at least two recent support tickets, or five or fewer active days in the prior 30 days. High risk means at least two signals, medium one, and low zero. Churn measures cancellation during the 30 days after observation. The dashboard sums the monthly subscription fees of customers who cancel. The pilot scenario applies a 10% recovery assumption to high-risk cancellations in the selected view.

## Limitations

The generator deliberately makes the three signals more common among customers who cancel. The tier results describe this simulated dataset. With real data, validate on a later cohort and use a holdout to measure the lift from outreach.
