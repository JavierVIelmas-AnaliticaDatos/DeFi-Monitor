
import os
import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine

# 1. Cargar variables de entorno
load_dotenv()

NEON_DB_URL = os.getenv("NEON_DB_URL")

if NEON_DB_URL and NEON_DB_URL.startswith("postgresql://"):
    NEON_DB_URL = NEON_DB_URL.replace("postgresql://", "postgresql+psycopg2://", 1)

engine = create_engine(NEON_DB_URL)

def cargar_datos_historicos():
    query = """
    SELECT 
        id,
        timestamp,
        dex,
        par,
        precio_usd,
        volumen_24h_usd,
        liquidez_usd,
        cambio_24h_pct
    FROM metricas_dex
    ORDER BY timestamp ASC;
    """
    try:
        df = pd.read_sql(query, con=engine)
        return df
    except Exception as e:
        print(f"❌ Error al consultar la base de datos: {e}")
        return None

def realizar_eda(df):
    print("=" * 60)
    print("📊 RESUMEN EJECUTIVO DE DATOS DEFI RECOLECTADOS")
    print("=" * 60)
    
    print(f"🔹 Total de registros analizados: {len(df)}")
    print(f"🔹 Primer registro: {df['timestamp'].min()}")
    print(f"🔹 Último registro:  {df['timestamp'].max()}")
    print(f"🔹 Pares monitoreados: {df['par'].unique().tolist()}\n")

    # 1. Análisis de Eficiencia de Capital (Volumen / Liquidez)
    df['eficiencia_capital'] = df['volumen_24h_usd'] / df['liquidez_usd']
    
    # 2. Métricas agrupadas por Par
    resumen_par = df.groupby('par').agg(
        Lecturas=('precio_usd', 'count'),
        Precio_Promedio=('precio_usd', 'mean'),
        Precio_Min=('precio_usd', 'min'),
        Precio_Max=('precio_usd', 'max'),
        Liquidez_Promedio_USD=('liquidez_usd', 'mean'),
        Eficiencia_Capital_Promedio=('eficiencia_capital', 'mean')
    ).reset_index()

    # Calcular el Spread Porcentual ((Max - Min) / Min) * 100
    resumen_par['Spread_%'] = (
        (resumen_par['Precio_Max'] - resumen_par['Precio_Min']) / resumen_par['Precio_Min']
    ) * 100

    print("--- 💡 MÉTRICAS CLAVE POR PAR DE LIQUIDEZ ---")
    print(resumen_par.to_string(index=False))
    print("\n")

    # 3. Detección de Mayor Volatilidad
    par_mas_volatil = resumen_par.sort_values(by='Spread_%', ascending=False).iloc[0]
    print(f"⚠️ Par con mayor variación de precio reciente: {par_mas_volatil['par']} (Spread: {par_mas_volatil['Spread_%']:.4f}%)")

if __name__ == "__main__":
    print("Consultando historial desde Neon PostgreSQL...\n")
    df_historico = cargar_datos_historicos()
    
    if df_historico is not None and not df_historico.empty:
        realizar_eda(df_historico)
    else:
        print("⚠️ No hay datos suficientes en la base de datos aún.")