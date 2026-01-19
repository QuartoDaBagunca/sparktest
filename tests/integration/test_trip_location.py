import pytest
from pyspark.sql import SparkSession
from pyspark.sql.types import (
    DoubleType,
    IntegerType,
    StringType,
    StructField,
    StructType,
    TimestampType,
)

from data_transformations.tripdata import trip_location

TRIPDATA_COLUMNS = [
    "VendorID",
    "tpep_pickup_datetime",
    "tpep_dropoff_datetime",
    "payment_type",
    "PULocationID",
    "DOLocationID",
    "trip_distance",
    "total_amount",
]

TAXI_ZONE_COLUMNS = [
    "LocationID",
    "Borough",
    "Zone",
]

TRIPDATA_SAMPLE_DATA = [
    [
        1,
        "2022-11-28 10:00:00",
        "2022-11-28 10:15:00",
        1,
        161,
        162,
        2.5,
        15.80,
    ],
    [
        2,
        "2022-12-01 14:30:00",
        "2022-12-01 15:00:00",
        1,
        230,
        231,
        5.2,
        25.50,
    ],
    [
        1,
        "2023-01-15 08:20:00",
        "2023-01-15 08:45:00",
        2,
        140,
        141,
        3.8,
        18.30,
    ],
]

TAXI_ZONE_SAMPLE_DATA = [
    [161, "Manhattan", "Midtown Center"],
    [162, "Manhattan", "Midtown East"],
    [230, "Queens", "Jackson Heights"],
    [231, "Queens", "Jamaica"],
    [140, "Manhattan", "Lenox Hill East"],
    [141, "Manhattan", "Lenox Hill West"],
]


def test_should_join_trip_data_with_zones_and_validate_trip_distance(
    spark_session: SparkSession,
) -> None:
    """
    Test that verifies trip_location joins trip data with taxi zones
    and validates the trip_distance column is preserved correctly.
    """
    # Create DataFrames
    tripdata_df = spark_session.createDataFrame(
        TRIPDATA_SAMPLE_DATA, TRIPDATA_COLUMNS
    )
    
    taxi_zone_df = spark_session.createDataFrame(
        TAXI_ZONE_SAMPLE_DATA, TAXI_ZONE_COLUMNS
    )

    # Run transformation
    result_df = trip_location.transform_trip_with_location(
        spark_session, tripdata_df, taxi_zone_df
    )

    # Validate schema - should have zone information columns
    expected_columns = [
        "VendorID",
        "tpep_pickup_datetime",
        "tpep_dropoff_datetime",
        "payment_type",
        "PULocationID",
        "PULocationZone",
        "PULocationBorough",
        "DOLocationID",
        "DOLocationZone",
        "DOLocationBorough",
        "trip_distance",
        "total_amount",
        "dt_processamento",
    ]
    
    assert result_df.columns == expected_columns
    
    # Validate trip_distance column type
    trip_distance_field = result_df.schema["trip_distance"]
    assert isinstance(trip_distance_field.dataType, DoubleType)
    
    # Validate data
    result_data = result_df.select(
        "VendorID",
        "tpep_pickup_datetime",
        "tpep_dropoff_datetime",
        "PULocationID",
        "PULocationZone",
        "PULocationBorough",
        "DOLocationID",
        "DOLocationZone",
        "DOLocationBorough",
        "trip_distance",
        "total_amount",
    ).collect()
    
    # Verify first record
    first_row = result_data[0]
    assert first_row["VendorID"] == 1
    assert first_row["PULocationID"] == 161
    assert first_row["PULocationZone"] == "Midtown Center"
    assert first_row["PULocationBorough"] == "Manhattan"
    assert first_row["DOLocationID"] == 162
    assert first_row["DOLocationZone"] == "Midtown East"
    assert first_row["DOLocationBorough"] == "Manhattan"
    assert first_row["trip_distance"] == 2.5
    assert first_row["total_amount"] == 15.80
    
    # Verify second record
    second_row = result_data[1]
    assert second_row["VendorID"] == 2
    assert second_row["PULocationZone"] == "Jackson Heights"
    assert second_row["DOLocationZone"] == "Jamaica"
    assert second_row["trip_distance"] == 5.2
    
    # Verify third record
    third_row = result_data[2]
    assert third_row["trip_distance"] == 3.8
    assert third_row["PULocationBorough"] == "Manhattan"
    assert third_row["DOLocationBorough"] == "Manhattan"
    
    # Verify all 3 records were returned
    assert len(result_data) == 3
