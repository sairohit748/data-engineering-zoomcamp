#!/usr/bin/env python
# coding: utf-8

import pandas as pd
from tqdm.auto import tqdm
import click
import sys
from sqlalchemy import create_engine
from pathlib import Path
import json


prefix = "https://github.com/DataTalksClub/nyc-tlc-data/releases/download/yellow/"

non_iterable_file_types = ["parquet"]


dtype = {
    "VendorID": "Int64",
    "passenger_count": "Int64",
    "trip_distance": "float64",
    "RatecodeID": "Int64",
    "store_and_fwd_flag": "string",
    "PULocationID": "Int64",
    "DOLocationID": "Int64",
    "payment_type": "Int64",
    "fare_amount": "float64",
    "extra": "float64",
    "mta_tax": "float64",
    "tip_amount": "float64",
    "tolls_amount": "float64",
    "improvement_surcharge": "float64",
    "total_amount": "float64",
    "congestion_surcharge": "float64",
}

parse_dates = ["tpep_pickup_datetime", "tpep_dropoff_datetime"]


def read_data(url, filetype, **kwargs) -> pd.DataFrame:
    if filetype.lower() == "csv":
        return pd.read_csv(url, **kwargs)
    elif filetype.lower() == "parquet":
        return pd.read_parquet(url, **kwargs)


@click.command()
@click.option("--pg-user", default="root", help="username for database")
@click.option("--pg-pass", default="root", help="password")
@click.option("--pg-host", default="localhost", help="PostgreSQL host")
@click.option("--pg-port", default=5432, type=int, help="PostgreSQL port")
@click.option("--pg-db", default="ny_taxi", help="PostgreSQL database name")
@click.option("--target-table", default="yellow_taxi_data", help="Target table name")
@click.option("--data-loc", help="location for data file", required=True)
@click.option("--data-form", default="csv", help="data file format", required=True)
@click.option("--data-opt", help="data options", required=False)
@click.option("--replace", default="True", help="replace behaviour", required=False)
def run(
    pg_user,
    pg_pass,
    pg_host,
    pg_port,
    pg_db,
    target_table,
    data_loc,
    data_form,
    replace,
    data_opt={},
):
    print(f"pg user:{pg_user}")
    print(f"pg pass:{pg_pass}")
    print(f"pg host:{pg_host}")
    print(f"pg port:{pg_port}")
    print(f"pg db:{pg_db}")
    print(f"target table:{target_table}")
    print(f"data location: {data_loc}")
    print(f"data file format: {data_form}")
    print(f"data options: {data_opt}")

    engine = create_engine(
        f"postgresql://{pg_user}:{pg_pass}@{pg_host}:{pg_port}/{pg_db}"
    )

    # df = pd.read_csv(
    #     prefix + "yellow_tripdata_2021-01.csv.gz",
    #     nrows=100,
    #     dtype=dtype,
    #     parse_dates=parse_dates,
    # )

    # data_loc = "https://github.com/DataTalksClub/nyc-tlc-data/releases/download/yellow/yellow_tripdata_2021-01.csv.gz"
    # file_format = "csv"
    # options = {"dtype":dtype,
    #            "parse_dates":parse_dates,
    #            "chunksize":100000,
    #            "iterator":True}

    data_opt = json.loads(data_opt) if data_opt else {}
    data = read_data(url=data_loc, filetype=data_form, **data_opt)

    first = True
    if data_form not in non_iterable_file_types:
        for df_chunk in tqdm(data):
            if first and eval(replace):
                # Create table schema (no data)
                df_chunk.head(0).to_sql(name=target_table, con=engine, if_exists="replace")
                first = False
                print("Table created")

            # Insert chunk
            df_chunk.to_sql(name=target_table, con=engine, if_exists="append")

            print("Inserted:", len(df_chunk))
    else:
        data.head(0).to_sql(name=target_table, con=engine, if_exists="replace")
        data.to_sql(name=target_table, con=engine, if_exists="append")



if __name__ == "__main__":
    print(sys.argv)
    run()
