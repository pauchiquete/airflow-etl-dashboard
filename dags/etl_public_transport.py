from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
import pandas as pd
import os
import logging
import sys

RAW_CSV = "/opt/airflow/data/raw_transport.csv"
CLEAN_PARQUET = "/opt/airflow/data/clean_transport.parquet"

with DAG(
    dag_id="etl_public_transport",
    start_date=datetime(2024, 1, 1),
    schedule_interval="@daily",
    catchup=False,
) as dag:

    def extract():
        sys.path.append("/opt/airflow/scripts")
        from generate_data import generate_transport_data
        generate_transport_data(out_path=RAW_CSV)

    def transform():
        df = pd.read_csv(RAW_CSV)

        df = df.drop_duplicates()
        df["passengers"] = pd.to_numeric(df["passengers"], errors="coerce")
        df["income"] = pd.to_numeric(df["income"], errors="coerce")

        df["passengers"].fillna(df["passengers"].median(), inplace=True)
        df["income"].fillna(df["income"].median(), inplace=True)

        df["date"] = pd.to_datetime(df["date"], errors="coerce")
        df = df.dropna(subset=["date"])

        df["income_per_passenger"] = df["income"] / df["passengers"]

        agg = df.groupby(["route", "date"]).agg(
            total_passengers=("passengers", "sum"),
            total_income=("income", "sum"),
            avg_income_per_passenger=("income_per_passenger", "mean"),
        ).reset_index()

        os.makedirs(os.path.dirname(CLEAN_PARQUET), exist_ok=True)
        agg.to_parquet(CLEAN_PARQUET, index=False)

    def load():
        if not os.path.exists(CLEAN_PARQUET):
            raise FileNotFoundError("No se creó el archivo limpio")

    t1 = PythonOperator(task_id="extract", python_callable=extract)
    t2 = PythonOperator(task_id="transform", python_callable=transform)
    t3 = PythonOperator(task_id="load", python_callable=load)

    t1 >> t2 >> t3
