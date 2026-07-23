import os
import requests
import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()

# 1. Verificar lectura de .env
db_url = os.getenv("NEON_DB_URL")
print(f"1. URL detectada en .env: {db_url}")

if not db_url:
    print("❌ ERROR: No se leyó NEON_DB_URL del archivo .env")
    exit()

if db_url.startswith("postgresql://"):
    db_url = db_url.replace("postgresql://", "postgresql+psycopg2://", 1)

# 2. Probar conexión con Neon
try:
    engine = create_engine(db_url)
    with engine.connect() as conn:
        res = conn.execute(text("SELECT current_database(), current_user;"))
        db_name, user = res.fetchone()
        print(f"2. ✅ Conexión exitosa a Neon! DB Activa: '{db_name}' | Usuario: '{user}'")
except Exception as e:
    print(f"2. ❌ ERROR de Conexión a la Base de Datos:\n{e}")
    exit()

# 3. Probar inserción directa de prueba
try:
    df_test = pd.DataFrame([{
        'dex': 'PRUEBA',
        'par': 'TEST/USDC',
        'precio_usd': 1.0,
        'volumen_24h_usd': 1000.0,
        'liquidez_usd': 5000.0,
        'cambio_24h_pct': 0.0
    }])
    df_test.to_sql('metricas_dex', con=engine, if_exists='append', index=False)
    print("3. ✅ Inserción de prueba realizada correctamente en 'metricas_dex'!")
except Exception as e:
    print(f"3. ❌ ERROR al insertar datos en la tabla 'metricas_dex':\n{e}")