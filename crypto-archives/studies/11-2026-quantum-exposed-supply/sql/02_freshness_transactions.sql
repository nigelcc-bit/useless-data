-- Row count and latest timestamp for transactions. Cost ~11.9 GB.
SELECT MAX(block_timestamp) AS max_block_timestamp, COUNT(*) AS n_rows
FROM `bigquery-public-data.crypto_bitcoin.transactions`
