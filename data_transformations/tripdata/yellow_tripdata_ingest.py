from pyspark.sql import DataFrame, SparkSession

file_credentials = "/home/sparkuser/.config/gcloud/application_default_credentials.json"

def filter_data(_spark: SparkSession, dataframe: DataFrame) -> DataFrame:
    
    dataframe.createOrReplaceTempView("trip_data")

    result = _spark.sql("""
        SELECT
            cd.*
            , CURRENT_DATE() AS dt_processamento
        FROM trip_data cd
        WHERE tpep_pickup_datetime BETWEEN DATE('2022-11-28') AND DATE('2023-02-28')
    """)

    return result

def run(
    spark: SparkSession, input_dataset_path: str, transformed_dataset_path: str
) -> None:
    input_dataset = spark.read.parquet(input_dataset_path)
    input_dataset.show()

    dataset_ingest = filter_data(spark, input_dataset)
    dataset_ingest.show()

    dataset_ingest.write.format("bigquery") \
        .option("credentialsFile", file_credentials) \
        .option("parentProject", "certificacao-2024-435515") \
        .option("temporaryGcsBucket", "certificacao-2024-435515-temp") \
        .option("table", "certificacao-2024-435515.demos.yellow_tripdata_2022-11_2023-02") \
        .mode("overwrite") \
    .save()