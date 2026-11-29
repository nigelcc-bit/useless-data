-- Value spent per (spend month, script type of the spent output). Inputs carry the
-- spent output's type and value. Full history ~140 GB.
SELECT DATE_TRUNC(DATE(block_timestamp), MONTH) AS month,
       type,
       SUM(value) AS sat_spent,
       COUNT(*) AS n_inputs,
       MAX(block_timestamp) AS max_ts
FROM `bigquery-public-data.crypto_bitcoin.inputs`
WHERE block_timestamp >= @start_ts AND block_timestamp < @end_ts
GROUP BY 1, 2
