-- Blocks per month with height range; subsidy schedule applied in Python. ~0.02 GB.
SELECT DATE_TRUNC(DATE(timestamp), MONTH) AS month, MIN(number) AS min_height,
       MAX(number) AS max_height, COUNT(*) AS n_blocks
FROM `bigquery-public-data.crypto_bitcoin.blocks`
GROUP BY 1
