import logging
import sys

from pyspark.sql import SparkSession

from data_transformations.tripdata import trip_location

LOG_FILENAME = "trip_location.log"
APP_NAME = "Trip Location Pipeline: Join Trip Data with Zones"
file_credentials = "/home/sparkuser/.config/gcloud/application_default_credentials.json"

if __name__ == "__main__":
    logging.basicConfig(filename=LOG_FILENAME, level=logging.INFO)
    arguments = sys.argv
    print(f"Argument list passed: {arguments}")
    print(f"length of argument = {len(arguments)}")

    if len(arguments) != 4:
        print("Usage: spark-submit process_trip_location.py <tripdata_table> <taxi_zone_table> <output_table>")
        print("Example: spark-submit process_trip_location.py "
              "certificacao-2024-435515.demos.yellow_tripdata_2022-11_2023-02 "
              "certificacao-2024-435515.demos.taxi_zone "
              "certificacao-2024-435515.demos.trip_with_zones")
        logging.warning("Required arguments not specified!")
        sys.exit(1)

    tripdata_table = arguments[1]
    taxi_zone_table = arguments[2]
    output_table = arguments[3]
    
    google_jar = "com.google.cloud.spark:spark-bigquery-with-dependencies_2.12:0.36.1"
    print("Google JAR: ", google_jar)

    spark = SparkSession.builder \
        .appName(APP_NAME) \
        .config("spark.jars.packages", google_jar) \
        .getOrCreate()
    
    tripdata_df = (
        spark.read.format("bigquery")
        .option("credentialsFile", file_credentials)
        .option("parentProject", "certificacao-2024-435515")
        .option('table', tripdata_table)
        .load()    
    )
    
    taxi_zone_df = (
        spark.read.format("bigquery")
        .option("credentialsFile", file_credentials)
        .option("parentProject", "certificacao-2024-435515")
        .option('table', taxi_zone_table)
        .load()    
    )

    logging.info("Application Initialized: " + spark.sparkContext.appName)
    logging.info(f"Trip Data Table: {tripdata_table}")
    logging.info(f"Taxi Zone Table: {taxi_zone_table}")
    logging.info(f"Output Table: {output_table}")
    
    trip_location.run(spark, tripdata_df, taxi_zone_df, output_table)
    
    logging.info("Application Done: " + spark.sparkContext.appName)
    spark.stop()
