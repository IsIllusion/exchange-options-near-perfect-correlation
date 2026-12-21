# Exchange-rate inputs

The two CSV files contain published observations for 31 December 2009 through 31 December 2025, inclusive. The opening observation provides the base for the first 2010 return. These are exchange rates, not traded option prices.

## European Central Bank

Source: ECB statistics, [Euro foreign exchange reference rates](https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html), [historical archive](https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip).

[ecb.csv](ecb.csv) retains the date and published USD, HKD and GBP observations in foreign currency units per euro. The dates are in ascending order. There are 4,098 complete rows. See the [ESCB policy on reuse of statistics](https://www.ecb.europa.eu/stats/ecb_statistics/governance_and_quality_framework/html/usage_policy.en.html) and [ECB disclaimer](https://www.ecb.europa.eu/services/using-our-site/disclaimer/html/index.en.html).

## Board of Governors of the Federal Reserve System

Source: Federal Reserve Board, [H.10 foreign exchange rates](https://www.federalreserve.gov/releases/h10/hist/), historical tables for the [euro](https://www.federalreserve.gov/releases/h10/hist/dat00_eu.htm) and [Hong Kong dollar](https://www.federalreserve.gov/releases/h10/hist/dat00_hk.htm).

[h10.csv](h10.csv) retains USD per EUR and HKD per USD. The dates are in ISO format. Unavailable observations marked ND are blank. Both series have 173 matching gaps among 4,175 dates. See the [Federal Reserve Board disclaimer](https://www.federalreserve.gov/disclaimer.htm).

## Interpretation and reuse

Both files are frozen extracts. No rate was interpolated, forward-filled or adjusted for outliers. See [checks.json](../results/checks.json) for the SHA-256 digests and [verify.py](../code/verify.py) for the transformations. Annual covariance estimates, price comparisons and graphics are calculations by the project and do not represent results or endorsements from either institution.

The repository's MITNC-1.0 terms cover the project's original contributions. They do not relicense third-party rates. Please retain the source acknowledgements and consult the respective data policies when reusing the inputs.
