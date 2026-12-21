# Revenue vs. Plan Dashboard

## Executive summary

- **Problem:** A reporting team needs to explain why net revenue fell short of plan and identify where to investigate first.
- **Finding:** Simulated net revenue was $818,302 against a $973,728 target, or 84.0% of plan. Technology / Marketplace was $78,573 below target and accounted for about 51% of the overall gap.
- **Recommendation:** Start the monthly review with Technology / Marketplace. Compare traffic, order volume, promotions, and returns before adjusting the channel budget.

## Cleaning and metric definitions

Processed 3,017 generated sales rows. Removed 14 exact duplicates, rejected 7 impossible discounts, and standardized 93 sets of dates or channel/category labels. The final sales table contains 2,996 transactions and joins to 144 target rows.

Net revenue is gross sales less discounts and refunds. The query uses integer cents, aggregates to month/category/channel before joining, and includes target-only and actual-only reporting keys. Net revenue, target, and transaction counts reconcile to the detail tables. Variance is actual minus target. Attainment is total actual divided by total target.

## Limitations

This is a net revenue report. Profitability needs cost and margin data. The variance identifies where the gap is concentrated and additional evidence is needed to explain it.
