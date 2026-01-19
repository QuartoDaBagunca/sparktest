import logging
import sys

from pyspark.sql import SparkSession

from data_transformations.tripdata import tripdata_transforme

LOG_FILENAME = "project.log"
APP_NAME = "Citibike Pipeline: Distance Calculation"

if __name__ == "__main__":
    logging.basicConfig(filename=LOG_FILENAME, level=logging.INFO)
    arguments = sys.argv
    print(f"Argument list passed: {arguments}")
    print(f"length of argument = {len(arguments)}")

    if len(arguments) != 3:
        logging.warning("Dataset file path and output path not specified!")
        sys.exit(1)

    dataset_path = arguments[1]
    output_path = arguments[2]
    google_jar = "com.google.cloud.spark:spark-bigquery-with-dependencies_2.12:0.36.1"
    print("Google JAR: ", google_jar)

    spark = SparkSession.builder \
        .appName(APP_NAME) \
        .config("spark.jars.packages"
                , google_jar
            ) \
        .getOrCreate()
    logging.info("Application Initialized: " + spark.sparkContext.appName)
    tripdata_transforme.run(spark, dataset_path, output_path)
    logging.info("Application Done: " + spark.sparkContext.appName)

    spark.stop()