import pandas as pd

def leer_excel(ruta):
    df = pd.read_excel(ruta)
    columnas = ["Nombre", "Teléfono", "Monto"]
    for col in columnas:
        if col not in df.columns:
            raise ValueError(f"Falta la columna '{col}' en el Excel.")
    df = df.dropna(subset=["Teléfono", "Monto"])
    return df
