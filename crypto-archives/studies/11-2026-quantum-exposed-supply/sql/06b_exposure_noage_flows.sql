-- Cheaper row-3 variant WITHOUT age bands (enough for validation checks V1, V3, V4).
-- Created-minus-spent by address first-spend month: no output-to-input hash join.
-- Returns flows; month-end stocks are cumulated in Python:
--   unspent(m, class, type) = sum created(c_m <= m) - sum spent(s_m <= m),
--   operational iff f_m <= m (non-structural types only).
-- Excludes the 150 BTC of unspendable coinbases (genesis + 2 BIP30 duplicates).
WITH
f AS (
  SELECT a, DATE_TRUNC(DATE(MIN(block_timestamp)), MONTH) AS f_m
  FROM `bigquery-public-data.crypto_bitcoin.inputs`, UNNEST(addresses) AS a
  WHERE block_timestamp < @end_ts
  GROUP BY a
),
cr AS (
  SELECT DATE_TRUNC(DATE(block_timestamp), MONTH) AS flow_m, type,
         addresses[SAFE_OFFSET(0)] AS a, value
  FROM `bigquery-public-data.crypto_bitcoin.outputs`
  WHERE block_timestamp < @end_ts
    AND NOT (type = 'pubkey' AND value = 5000000000
             AND block_timestamp IN (TIMESTAMP '2009-01-03 18:15:05', TIMESTAMP '2010-11-14 08:37:28',
                                     TIMESTAMP '2010-11-14 17:59:48'))
),
spx AS (
  SELECT DATE_TRUNC(DATE(block_timestamp), MONTH) AS flow_m, type,
         addresses[SAFE_OFFSET(0)] AS a, value
  FROM `bigquery-public-data.crypto_bitcoin.inputs`
  WHERE block_timestamp < @end_ts
)
SELECT 'created' AS side, cr.flow_m, cr.type,
       IF(cr.type IN ('pubkey', 'multisig', 'witness_v1_taproot'), NULL, f.f_m) AS f_m,
       SUM(cr.value) AS sat, COUNT(*) AS n
FROM cr LEFT JOIN f USING (a)
GROUP BY 1, 2, 3, 4
UNION ALL
SELECT 'spent', spx.flow_m, spx.type,
       IF(spx.type IN ('pubkey', 'multisig', 'witness_v1_taproot'), NULL, f.f_m),
       SUM(spx.value), COUNT(*)
FROM spx LEFT JOIN f USING (a)
GROUP BY 1, 2, 3, 4
