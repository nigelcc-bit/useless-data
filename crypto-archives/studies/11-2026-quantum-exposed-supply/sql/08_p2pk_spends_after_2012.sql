-- Every P2PK spend after 2012: spend time, block, BTC (no txid; txid adds ~236 GB).
SELECT block_timestamp, block_number, SUM(value) AS sat_spent, COUNT(*) AS n_inputs
FROM `bigquery-public-data.crypto_bitcoin.inputs`
WHERE block_timestamp >= TIMESTAMP '2013-01-01' AND block_timestamp < @end_ts AND type = 'pubkey'
GROUP BY 1, 2
