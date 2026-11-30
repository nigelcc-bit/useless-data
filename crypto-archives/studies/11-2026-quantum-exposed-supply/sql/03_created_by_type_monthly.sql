-- Excludes provably unspendable coinbases (matched on columns already scanned, so no extra bytes): genesis (height 0) and the two earlier BIP30
-- duplicates overwritten at heights 91842 and 91880 (150 BTC total; see 07_special_coinbases.sql).
-- Value created per (month, script type). Partition-pruned on block_timestamp.
-- Full history ~157 GB (block_timestamp, type, value).
SELECT DATE_TRUNC(DATE(block_timestamp), MONTH) AS month,
       type,
       SUM(value) AS sat_created,
       COUNT(*) AS n_outputs,
       MAX(block_timestamp) AS max_ts
FROM `bigquery-public-data.crypto_bitcoin.outputs`
WHERE block_timestamp >= @start_ts AND block_timestamp < @end_ts
  AND NOT (type = 'pubkey' AND value = 5000000000
           AND block_timestamp IN (TIMESTAMP '2009-01-03 18:15:05',   -- height 0 (genesis)
                                   TIMESTAMP '2010-11-14 08:37:28',   -- height 91722 (dup of 91880)
                                   TIMESTAMP '2010-11-14 17:59:48'))  -- height 91812 (dup of 91842)
GROUP BY 1, 2
