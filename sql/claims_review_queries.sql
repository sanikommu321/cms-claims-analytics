-- CMS Claims Analytics: reviewable SQL translations of the Python metrics.
-- Table name assumes a warehouse copy of the CMS 2024 release.

-- 1) National payment concentration by HCPCS.
SELECT
    HCPCS_Cd AS hcpcs_code,
    HCPCS_Desc AS procedure_description,
    SUM(Tot_Srvcs * Avg_Mdcr_Pymt_Amt) AS estimated_medicare_payment
FROM cms_geo_service_2024
WHERE Rndrng_Prvdr_Geo_Lvl = 'National'
GROUP BY HCPCS_Cd, HCPCS_Desc
ORDER BY estimated_medicare_payment DESC
LIMIT 5;

-- Result from the 2024 run:
-- 99214  Established patient office visit       $8.53B
-- 99213  Established patient office visit       $4.04B

-- 2) Weighted payment per service by state or D.C.
SELECT
    Rndrng_Prvdr_Geo_Desc AS geography,
    SUM(Tot_Srvcs * Avg_Mdcr_Pymt_Amt)
        / NULLIF(SUM(Tot_Srvcs), 0) AS weighted_payment_per_service
FROM cms_geo_service_2024
WHERE Rndrng_Prvdr_Geo_Desc IN (
    'Alabama', 'Alaska', 'Arizona', 'Arkansas', 'California',
    'Colorado', 'Connecticut', 'Delaware', 'Florida', 'Georgia',
    'Hawaii', 'Idaho', 'Illinois', 'Indiana', 'Iowa', 'Kansas',
    'Kentucky', 'Louisiana', 'Maine', 'Maryland', 'Massachusetts',
    'Michigan', 'Minnesota', 'Mississippi', 'Missouri', 'Montana',
    'Nebraska', 'Nevada', 'New Hampshire', 'New Jersey', 'New Mexico',
    'New York', 'North Carolina', 'North Dakota', 'Ohio', 'Oklahoma',
    'Oregon', 'Pennsylvania', 'Rhode Island', 'South Carolina',
    'South Dakota', 'Tennessee', 'Texas', 'Utah', 'Vermont',
    'Virginia', 'Washington', 'West Virginia', 'Wisconsin', 'Wyoming',
    'District of Columbia'
)
GROUP BY Rndrng_Prvdr_Geo_Desc
ORDER BY weighted_payment_per_service DESC
LIMIT 5;

-- Result from the 2024 run:
-- District of Columbia  $46.76
-- Idaho                 $46.72
