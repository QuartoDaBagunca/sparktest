from pyspark.sql import DataFrame, SparkSession

file_credentials = "/home/sparkuser/.config/gcloud/application_default_credentials.json"


def transform_trip_with_location(
    _spark: SparkSession, 
    tripdata_df: DataFrame, 
    taxi_zone_df: DataFrame
) -> DataFrame:
    """
    Join trip data with taxi zone information for pickup and dropoff locations.
    """
    # Create temporary views
    tripdata_df.createOrReplaceTempView("yellow_tripdata")
    taxi_zone_df.createOrReplaceTempView("taxi_zone")

    # Apply the transformation query
    result = _spark.sql("""
        SELECT
            VendorID,
            tpep_pickup_datetime,
            tpep_dropoff_datetime,
            payment_type,
            PULocationID,
            tx_pull.Zone AS PULocationZone,
            tx_pull.Borough AS PULocationBorough,
            DOLocationID,
            tx_down.Zone AS DOLocationZone,
            tx_down.Borough AS DOLocationBorough,
            trip_distance,
            total_amount,
            CURRENT_TIMESTAMP() AS dt_processamento
        FROM yellow_tripdata
        JOIN taxi_zone AS tx_pull 
          ON PULocationID = tx_pull.LocationID
        JOIN taxi_zone AS tx_down 
          ON DOLocationID = tx_down.LocationID
    """)

    return result


def run(
    spark: SparkSession, 
    tripdata_df: DataFrame, 
    taxi_zone_df: DataFrame, 
    output_table: str
) -> None:
    """
    Transform trip data with zone information and write to BigQuery.
    
    Args:
        spark: SparkSession
        tripdata_df: DataFrame with trip data
        taxi_zone_df: DataFrame with taxi zones
        output_table: BigQuery table to write results (e.g., 'project.dataset.table')
    """
    tripdata_df.show(5)
    taxi_zone_df.show(5)

    # Transform data
    result_df = transform_trip_with_location(spark, tripdata_df, taxi_zone_df)
    result_df.show(10)

    # Write to BigQuery
    result_df.write.format("bigquery") \
        .option("credentialsFile", file_credentials) \
        .option("parentProject", "certificacao-2024-435515") \
        .option("temporaryGcsBucket", "certificacao-2024-435515-temp") \
        .option("table", output_table) \
        .mode("overwrite") \
        .save()
