import pandas as pd
import numpy as np
import os

def generate_transport_data(out_path='../data/raw_transport.csv', days=180):
    dates = pd.date_range(start="2024-01-01", periods=days, freq='D')

    routes = ['Ruta 1', 'Ruta 2', 'Ruta 3', 'Ruta 4']
    transport_type = ['bus', 'metro']

    data = []

    for route in routes:
        base = np.random.randint(300, 1200)
        for date in dates:
            passengers = max(50, int(np.random.normal(base, 100)))
            income = passengers * np.random.uniform(8, 12)
            type_transport = np.random.choice(transport_type)

            data.append([
                date.strftime('%Y-%m-%d'),
                route,
                type_transport,
                passengers,
                round(income, 2)
            ])

    df = pd.DataFrame(data, columns=[
        'date', 'route', 'transport_type', 'passengers', 'income'
    ])

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    df.to_csv(out_path, index=False)
    print(f"Datos de transporte generados en {out_path}")

if __name__ == "__main__":
    generate_transport_data()
