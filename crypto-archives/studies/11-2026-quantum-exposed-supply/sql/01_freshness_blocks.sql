-- Freshness and block-level supply inputs. Cost ~0.02 GB.
SELECT MAX(timestamp) AS max_block_timestamp, MAX(number) AS max_height, COUNT(*) AS n_blocks
FROM `bigquery-public-data.crypto_bitcoin.blocks`
