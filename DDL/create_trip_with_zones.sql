CREATE OR REPLACE TABLE `demos.trip_with_zones` (
  VendorID INT64
  , tpep_pickup_datetime TIMESTAMP
  , tpep_dropoff_datetime TIMESTAMP
  , payment_type STRING
  , PULocationID INT64
  , PULocationZone STRING
  , PULocationBorough STRING
  , DOLocationID INT64
  , DOLocationZone STRING
  , DOLocationBorough STRING
  , trip_distance FLOAT64
  , total_amount FLOAT64
  , dt_processamento TIMESTAMP
)
PARTITION BY 
  DATE(tpep_pickup_datetime)
CLUSTER BY
  VendorID
  , tpep_dropoff_datetime
OPTIONS(description="Tabela de viagens de táxi enriquecida com informações de zonas de pickup e dropoff. Contém dados das viagens combinados com nomes de zonas e boroughs do NYC Taxi Zone Lookup, processados via Spark.");