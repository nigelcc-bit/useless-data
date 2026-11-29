-- Genesis block coinbase and BIP30 duplicate coinbase txids (heights 91722/91842, 91812/91880).
-- Partition-pruned to 2009-2010. ~1 GB.
SELECT block_number, transaction_hash, `index`, value, type, block_timestamp
FROM `bigquery-public-data.crypto_bitcoin.outputs`
WHERE block_timestamp < TIMESTAMP '2010-12-01'
  AND (block_number IN (0, 91722, 91812, 91842, 91880)
       OR transaction_hash IN (
         'd5d27987d2a3dfc724e359870c6644b40e497bdc0589a033220fe15429d88599',
         'e3bf3d07d4b0375638d5f1db5255fe07ba2c4cb067cd81b84ee974b6585fb468'))
