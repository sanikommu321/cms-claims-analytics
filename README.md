# CMS Claims Analytics

An insurance-oriented analytics project using the real 2024 CMS Medicare Physician & Other Practitioners public-use dataset.

## What this demonstrates

- ingesting a federal public-data API release;
- validating a 268,350-row healthcare utilization dataset;
- translating services and average Medicare payment into reviewable aggregate findings;
- producing a lightweight chart without hiding the calculation or its limitations.

## Data source

The analysis uses the official CMS **Medicare Physician & Other Practitioners — by Geography and Service** release. CMS identifies the latest available release as 2024.

- [CMS dataset overview](https://data.cms.gov/provider-summary-by-type-of-service/medicare-physician-other-practitioners/medicare-physician-other-practitioners-by-geography-and-service)
- [CMS interactive data/API page](https://data.cms.gov/provider-summary-by-type-of-service/medicare-physician-other-practitioners/medicare-physician-other-practitioners-by-geography-and-service/data)
- API dataset id: `0c75b0b3-b40f-4007-a5ac-f9f2fed95862`

The raw CMS file is not committed to GitHub. The release can be refreshed from the API and the analysis rerun.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

curl -L 'https://data.cms.gov/data-api/v1/dataset/0c75b0b3-b40f-4007-a5ac-f9f2fed95862/data?size=300000' \
  -o cms_geo_service_2024.json

python analysis.py --input cms_geo_service_2024.json --output-dir outputs
```

The script also accepts a CSV export with the same CMS columns.

## Results from the 2024 release

The run processed **268,350 rows**, including **13,463 national rows**. The top five procedures by estimated Medicare payment were:

| Rank | HCPCS | Procedure | Estimated Medicare payment |
|---:|---|---|---:|
| 1 | 99214 | Established patient office visit, moderate decision making | $8.53B |
| 2 | 99213 | Established patient office visit, low decision making | $4.04B |
| 3 | 99233 | Subsequent hospital care, moderate decision making | $2.10B |
| 4 | 99232 | Subsequent hospital care, moderate decision making | $2.09B |
| 5 | J0178 | Injection, aflibercept, 1 mg | $1.77B |

> **Coding-label note:** The CMS source text in this release describes HCPCS 99233 as “moderate decision making.” That label should be verified against current coding guidance before using it for billing or compliance decisions; this project treats the discrepancy as a documentation review item.

Among the 50 states and Washington, D.C., the highest weighted Medicare payment per service was:

| Rank | Geography | Weighted payment per service |
|---:|---|---:|
| 1 | District of Columbia | $46.76 |
| 2 | Idaho | $46.72 |
| 3 | Montana | $43.76 |
| 4 | Vermont | $42.43 |
| 5 | California | $42.01 |

![Top five procedures by estimated Medicare payment](outputs/top-procedures-by-payment.svg)

The machine-readable output is in [`outputs/findings.json`](outputs/findings.json). A warehouse-friendly SQL translation of the two review queries and their observed results is in [`sql/claims_review_queries.sql`](sql/claims_review_queries.sql).

## Metric definitions and limitations

`estimated_payment = Tot_Srvcs × Avg_Mdcr_Pymt_Amt`. This is an aggregate analytical estimate, not a beneficiary bill and not a fraud label. The state comparison is `sum(estimated payment) / sum(services)` across rows for each state or D.C.; it is affected by procedure mix, place of service, and CMS suppression/rounding rules.

The CMS page notes that beneficiary counts below 11 are redacted. Outliers should therefore be treated as analyst-review signals, not conclusions about a provider, state, or procedure.
