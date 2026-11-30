-- Daily BTC spent from outputs whose age at spend is >= @min_age_s seconds
-- (full run: 10 years = 3652.5 days = 315576000 s). Creation time = block_timestamp of the
-- spent output's transaction. Spends from @start_ts (no 10y-old coin exists before 2019-01-03).
WITH tx AS (
  SELECT `hash`, block_timestamp AS c_ts FROM `bigquery-public-data.crypto_bitcoin.transactions`
  WHERE block_timestamp < TIMESTAMP_SUB(@end_ts, INTERVAL @min_age_s SECOND)
)
SELECT DATE(i.block_timestamp) AS day, SUM(i.value) AS sat_spent, COUNT(*) AS n_inputs
FROM `bigquery-public-data.crypto_bitcoin.inputs` i
JOIN tx ON i.spent_transaction_hash = tx.`hash`
WHERE i.block_timestamp >= @start_ts AND i.block_timestamp < @end_ts
  AND TIMESTAMP_DIFF(i.block_timestamp, tx.c_ts, SECOND) >= @min_age_s
GROUP BY 1
