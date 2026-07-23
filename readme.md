# ⚡ DeFi Market & Arbitrage Monitor

Aplicación de analítica financiera en tiempo real para el monitoreo de liquidez, precios y volumen en piscinas de *Uniswap V3, alimentada por la API de DexScreener y almacenada en una arquitectura en la nube con **PostgreSQL (Neon Cloud)* y *Streamlit*.

## 🚀 Arquitectura del Proyecto

[DexScreener API] ── (REST/JSON)──> [Collector ETL (Python)] ──> [Neon PostgreSQL] ──> [Streamlit Dashboard]

## 🛠️ Tecnologías Utilizadas

•⁠  ⁠*Lenguaje:* Python 3.14
•⁠  ⁠*Conexión & Ingestión:* Requests, Pandas, SQLAlchemy, Psycopg2
•⁠  ⁠*Base de Datos:* PostgreSQL (Neon Cloud)
•⁠  ⁠*Visualización:* Streamlit, Plotly
•⁠  ⁠*Control de Versiones:* Git & GitHub

## 📊 Características Clave

•⁠  ⁠*Ingestión Continua:* Captura de métricas de liquidez, precios en USD, volumen de 24h y porcentaje de cambio.
•⁠  ⁠*Análisis Financiero (EDA):* Cálculo de eficiencia de capital ($Volumen / Liquidez$) y detección de spreads de volatilidad.
•⁠  ⁠*Dashboard Interactivo:* Interfaz gráfica con filtros por par de tokens, métricas clave (KPIs) y gráficos en tiempo real.

## ⚙️ Instalación y Configuración Local

1.⁠ ⁠*Clonar el repositorio:*
   ```bash
   git clone [https://github.com/javiervielmas-analiticadatos/DeFi-Monitor.git](https://github.com/javiervielmas-analiticadatos/DeFi-Monitor.git)
   cd DeFi-Monitor

Crear e Iniciar Variables de Entorno
Ejecutar en una Terminal 

python3 -m venv env
source env/bin/activate
pip install -r requirements.txt


Crear Archivo .env

NEON_DB_URL=postgresql://usuario:password@ep-xyz.us-east-2.aws.neon.tech/neondb?sslmode=require

Ejecutar Recolector de Datos

python3 DeFi-Collector.py

