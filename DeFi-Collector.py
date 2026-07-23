import os
import time
import requests
import pandas as pd
from datetime import datetime
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

# 1. Cargar variables de entorno (.env)
load_dotenv()

NEON_DB_URL = os.getenv("NEON_DB_URL")

if not NEON_DB_URL:
    print("❌ Error: No se encontró NEON_DB_URL en el archivo .env")
    exit()

# Ajustar prefijo para SQLAlchemy si es necesario
if NEON_DB_URL.startswith("postgresql://"):
    NEON_DB_URL = NEON_DB_URL.replace("postgresql://", "postgresql+psycopg2://", 1)

engine = create_engine(NEON_DB_URL)

# 2. Crear la tabla en Neon si no existe
def inicializar_tabla():
    query_tabla = """
    CREATE TABLE IF NOT EXISTS metricas_dex (
        id SERIAL PRIMARY KEY,
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        dex VARCHAR(50),
        par VARCHAR(50),
        precio_usd NUMERIC(18, 6),
        volumen_24h_usd NUMERIC(18, 2),
        liquidez_usd NUMERIC(18, 2),
        cambio_24h_pct NUMERIC(8, 2)
    );
    """
    try:
        with engine.connect() as conn:
            conn.execute(text(query_tabla))
            conn.commit()
        print("✅ Tabla 'metricas_dex' lista en Neon PostgreSQL.")
    except Exception as e:
        print(f"❌ Error al crear la tabla: {e}")

# 3. Consultar la API de DexScreener
BUSQUEDA_URL = "https://api.dexscreener.com/latest/dex/search?q=uniswap%20eth"

def obtener_datos_pools():
    headers = {'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)'}
    try:
        respuesta = requests.get(BUSQUEDA_URL, headers=headers, timeout=10)
        if respuesta.status_code == 200:
            datos = respuesta.json()
            pairs = datos.get('pairs', [])
            
            uniswap_pairs = [
                p for p in pairs 
                if p.get('chainId') == 'ethereum' and 'uniswap' in p.get('dexId', '').lower()
            ]
            return uniswap_pairs[:5]
        return None
    except Exception as e:
        print(f"❌ Error de conexión con la API: {e}")
        return None

# 4. Guardar los registros en PostgreSQL
def guardar_en_neon(pairs):
    registros = []
    fecha_actual = datetime.now()
    
    for pair in pairs:
        base_symbol = pair.get('baseToken', {}).get('symbol', 'N/A')
        quote_symbol = pair.get('quoteToken', {}).get('symbol', 'N/A')
        
        registros.append({
            'timestamp': fecha_actual,
            'dex': pair.get('dexId', 'N/A').upper(),
            'par': f"{base_symbol}/{quote_symbol}",
            'precio_usd': float(pair.get('priceUsd', 0)),
            'volumen_24h_usd': float(pair.get('volume', {}).get('h24', 0)),
            'liquidez_usd': float(pair.get('liquidity', {}).get('usd', 0)),
            'cambio_24h_pct': float(pair.get('priceChange', {}).get('h24', 0))
        })
        
    df = pd.DataFrame(registros)
    
    try:
        # Inserción eficiente usando pandas y sqlalchemy
        df.to_sql('metricas_dex', con=engine, if_exists='append', index=False)
        print(f"[{fecha_actual.strftime('%H:%M:%S')}] 🚀 {len(registros)} registros guardados exitosamente en Neon Cloud.")
    except Exception as e:
        print(f"❌ Error al insertar en Neon: {e}")

# 5. Bucle de recolección continua
if __name__ == "__main__":
    inicializar_tabla()
    print("\nIniciando recolector de datos DeFi (Presiona Ctrl+C para detener)...\n")
    
    try:
        while True:
            pairs = obtener_datos_pools()
            if pairs:
                guardar_en_neon(pairs)
            else:
                print("⚠️ No se obtuvieron datos en este ciclo.")
            
            # Consultamos cada 30 segundos
            time.sleep(30)
            
    except KeyboardInterrupt:
        print("\n🛑 Recolector detenido correctamente.")