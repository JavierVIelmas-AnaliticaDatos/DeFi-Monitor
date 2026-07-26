import os
import streamlit as st
import pandas as pd
import plotly.express as px
from dotenv import load_dotenv
from sqlalchemy import create_engine

# Configuración de la página
st.set_page_config(
    page_title="DeFi Market & Arbitrage Monitor",
    page_icon="⚡",
    layout="wide"
)

# Cargar conexión a la base de datos
load_dotenv()

NEON_DB_URL = st.secrets.get("NEON_DB_URL", os.getenv("NEON_DB_URL"))

if NEON_DB_URL and NEON_DB_URL.startswith("postgresql://"):
    NEON_DB_URL = NEON_DB_URL.replace("postgresql://", "postgresql+psycopg2://", 1)
elif NEON_DB_URL and NEON_DB_URL.startswith("postgres://"):
    NEON_DB_URL = NEON_DB_URL.replace("postgres://", "postgresql+psycopg2://", 1)
    
    
@st.cache_resource
def get_engine():
    return create_engine(NEON_DB_URL)

engine = get_engine()

# Consulta de datos omitiendo registros de prueba
@st.cache_data(ttl=15)
def cargar_datos():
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
    WHERE par != 'TEST/USDC'
    ORDER BY timestamp DESC;
    """
    return pd.read_sql(query, con=engine)

# Encabezado principal
st.title("⚡ Monitor de Liquidez y Oportunidades DeFi")
st.markdown("Analítica en tiempo real de piscinas de Uniswap V3 almacenadas en *Neon PostgreSQL*.")

df = cargar_datos()

if df.empty:
    st.warning("No hay datos disponibles en la base de datos.")
    st.stop()

# --- BARRA LATERAL (Filtros) ---
st.sidebar.header("🎯 Filtros y Controles")
pares_disponibles = df['par'].unique().tolist()
pares_seleccionados = st.sidebar.multiselect(
    "Selecciona Pares a Monitorear:",
    options=pares_disponibles,
    default=pares_disponibles
)

df_filtrado = df[df['par'].isin(pares_seleccionados)]

# --- SECCIÓN DE KPIS ---
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total Registros", len(df_filtrado))

with col2:
    max_liquidez_par = df_filtrado.groupby('par')['liquidez_usd'].mean().idxmax()
    st.metric("Par Mayor Liquidez", max_liquidez_par)

with col3:
    # Par con mayor variación porcentual entre su precio min y max
    spreads = df_filtrado.groupby('par')['precio_usd'].agg(lambda x: ((x.max() - x.min()) / x.min() * 100) if x.min() > 0 else 0)
    top_spread_par = spreads.idxmax() if not spreads.empty else "N/A"
    top_spread_val = spreads.max() if not spreads.empty else 0.0
    st.metric("Mayor Spread Volatilidad", top_spread_par, f"{top_spread_val:.2f}%")

with col4:
    volumen_total = df_filtrado['volumen_24h_usd'].max()
    st.metric("Volumen 24h Máximo", f"${volumen_total:,.0f}")

st.markdown("---")

# --- GRÁFICOS DE PRECIO Y LIQUIDEZ ---
tab1, tab2, tab3 = st.tabs(["📈 Histórico de Precios", "💧 Comparativa de Liquidez", "📋 Tabla de Datos"])

with tab1:
    st.subheader("Evolución del Precio en el Tiempo (USD)")
    fig_precio = px.line(
        df_filtrado,
        x='timestamp',
        y='precio_usd',
        color='par',
        markers=True,
        title="Tendencia de Precio por Par"
    )
    fig_precio.update_layout(xaxis_title="Tiempo", yaxis_title="Precio (USD)")
    st.plotly_chart(fig_precio, width='stretch') 
    #    st.plotly_chart(fig_precio, use_container_width=True)

with tab2:
    st.subheader("Relación Volumen vs. Liquidez (TVL)")
    df_promedios = df_filtrado.groupby('par').agg({
        'liquidez_usd': 'mean',
        'volumen_24h_usd': 'mean'
    }).reset_index()

    fig_liquidez = px.bar(
        df_promedios,
        x='par',
        y=['liquidez_usd', 'volumen_24h_usd'],
        barmode='group',
        title="Promedio de Liquidez (TVL) y Volumen 24h por Par",
        labels={'value': 'USD', 'variable': 'Métrica'}
    )
    st.plotly_chart(fig_liquidez, width='stretch')  
    #    st.plotly_chart(fig_liquidez, use_container_width=True)

with tab3:
    st.subheader("Últimas Lecturas Registradas")
    st.dataframe(df_filtrado[['timestamp', 'dex', 'par', 'precio_usd', 'volumen_24h_usd', 'liquidez_usd', 'cambio_24h_pct']].head(50), width='stretch') 
    #sst.dataframe(df_filtrado[['timestamp', 'dex', 'par', 'precio_usd', 'volumen_24h_usd', 'liquidez_usd', 'cambio_24h_pct']].head(50), use_container_width=True)
