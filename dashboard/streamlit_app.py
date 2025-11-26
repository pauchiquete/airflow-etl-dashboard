import streamlit as st
import pandas as pd
import os
import plotly.express as px

DATA_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'clean_transport.parquet')

st.set_page_config(page_title="Dashboard Transporte Público", layout="wide")
st.title("Dashboard de Uso de Transporte Público")

if not os.path.exists(DATA_PATH):
    st.error("Ejecuta primero el DAG en Airflow")
else:
    df = pd.read_parquet(DATA_PATH)

    total_passengers = int(df['total_passengers'].sum())
    st.metric("Total de Pasajeros Registrados", total_passengers)

    route = st.selectbox("Selecciona una Ruta", df['route'].unique())
    df_route = df[df['route'] == route]

    fig1 = px.line(
        df_route,
        x='date',
        y='total_passengers',
        title=f"Pasajeros por Día - {route}"
    )
    st.plotly_chart(fig1, use_container_width=True)

    agg = df.groupby('route')['total_passengers'].mean().reset_index()
    fig2 = px.bar(
        agg,
        x='route',
        y='total_passengers',
        title="Promedio de Pasajeros por Ruta"
    )
    st.plotly_chart(fig2, use_container_width=True)
