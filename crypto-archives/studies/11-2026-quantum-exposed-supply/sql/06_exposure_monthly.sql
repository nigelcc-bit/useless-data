-- Excludes provably unspendable coinbases (matched on columns already scanned, so no extra bytes): genesis (height 0) and the two earlier BIP30
-- duplicates overwritten at heights 91842 and 91880 (150 BTC total; see 07_special_coinbases.sql).
-- Month-end unspent value by exposure class x script type x age band (PREREG definitions).
-- Uses only data with block_timestamp < @end_ts (end_ts = first instant after the last
-- month-end). Full history ~1 TB: NOT runnable under the per-query cap as one job.
WITH
o AS (
  SELECT transaction_hash AS h, `index` AS i, block_timestamp AS c_ts, type, value,
         addresses[SAFE_OFFSET(0)] AS a
  FROM `bigquery-public-data.crypto_bitcoin.outputs`
  WHERE block_timestamp < @end_ts
  AND NOT (type = 'pubkey' AND value = 5000000000
           AND block_timestamp IN (TIMESTAMP '2009-01-03 18:15:05',   -- height 0 (genesis)
                                   TIMESTAMP '2010-11-14 08:37:28',   -- height 91722 (dup of 91880)
                                   TIMESTAMP '2010-11-14 17:59:48'))  -- height 91812 (dup of 91842)
),
sp AS (  -- spend time per output key
  SELECT spent_transaction_hash AS h, spent_output_index AS i, MIN(block_timestamp) AS s_ts
  FROM `bigquery-public-data.crypto_bitcoin.inputs`
  WHERE block_timestamp < @end_ts
  GROUP BY 1, 2
),
f AS (  -- address first-spend time (public key / script revealed)
  SELECT a, MIN(block_timestamp) AS f_ts
  FROM `bigquery-public-data.crypto_bitcoin.inputs`, UNNEST(addresses) AS a
  WHERE block_timestamp < @end_ts
  GROUP BY a
),
x AS (
  SELECT DATE(o.c_ts) AS c_d,
         DATE_TRUNC(DATE(sp.s_ts), MONTH) AS s_m,
         IF(o.type IN ('pubkey', 'multisig', 'witness_v1_taproot'), NULL,
            DATE_TRUNC(DATE(f.f_ts), MONTH)) AS f_m,
         o.type,
         SUM(o.value) AS sat, COUNT(*) AS n
  FROM o
  LEFT JOIN sp ON o.h = sp.h AND o.i = sp.i
  LEFT JOIN f ON o.a = f.a
  GROUP BY 1, 2, 3, 4
),
grid AS (  -- one row per (group, month-end m) while unspent at m
  SELECT x.*, LAST_DAY(mm) AS m
  FROM x, UNNEST(GENERATE_DATE_ARRAY(DATE_TRUNC(c_d, MONTH),
                 IFNULL(DATE_SUB(s_m, INTERVAL 1 MONTH), DATE_SUB(DATE(@end_ts), INTERVAL 1 MONTH)),
                 INTERVAL 1 MONTH)) AS mm
)
SELECT m AS month_end,
       CASE WHEN type IN ('pubkey', 'multisig', 'witness_v1_taproot') THEN 'structural'
            WHEN f_m IS NOT NULL AND f_m <= m THEN 'operational'
            ELSE 'not_exposed' END AS exposure_class,
       type,
       CASE WHEN DATE_DIFF(m, c_d, DAY) < 365.25 THEN '<1y'
            WHEN DATE_DIFF(m, c_d, DAY) < 3 * 365.25 THEN '1-3y'
            WHEN DATE_DIFF(m, c_d, DAY) < 5 * 365.25 THEN '3-5y'
            WHEN DATE_DIFF(m, c_d, DAY) < 10 * 365.25 THEN '5-10y'
            ELSE '>10y' END AS age_band,
       SUM(sat) AS sat_unspent, SUM(n) AS n_outputs
FROM grid
GROUP BY 1, 2, 3, 4
