# Delivery Operations Scorecard

## Executive summary

- **Problem:** An operations manager needs to identify where delivery performance is below the 90% on-time target.
- **Finding:** South delivered 75.9% on time and accounted for 49.9% of all late deliveries in the simulated year.
- **Recommendation:** Audit dispatch and transit records for South first. Add carrier and reason codes to separate dispatch delays from transit delays before changing staffing or carriers.

## Cleaning and metric definitions

Processed 6,103 generated export rows. Removed 27 exact duplicates by order ID, rejected 14 records with invalid status values, and standardized dates or labels in 187 retained rows. The final dataset contains 6,062 orders.

On-time rate is deliveries taking four days or fewer divided by completed deliveries. Cancelled orders count toward total order volume and are excluded from on-time rate and average transit time. The dashboard recomputes rates from counts each time a region or quarter filter changes.

## Limitations

The simulated data identifies where to investigate. Carrier, warehouse, and root-cause data would be needed to explain individual delays or estimate savings.
