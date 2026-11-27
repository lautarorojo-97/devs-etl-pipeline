import sqlite3
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

print("🚀 Iniciando Pipeline ETL - .dEVS Analytics...")

# ==========================================
# 1. EXTRACT (Simulación de fuente cruda con datos sucios)
# ==========================================
np.random.seed(42)
productos = [
    ("ERP Cloud Licencia Anual", "Software", 1200.0, 350.0),
    ("Desarrollo Web Corporativo", "Servicios", 850.0, 280.0),
    ("Mantenimiento & Soporte Mensual", "Servicios", 300.0, 90.0),
    ("Auditoría de Seguridad & Datos", "Consultoría", 950.0, 310.0),
    ("Integración API / E-Commerce", "Software", 1100.0, 390.0),
]
regiones = ["CABA", "GBA Oeste", "GBA Norte", "Córdoba", "Rosario", None]

registros = []
fecha_base = datetime(2026, 1, 1)

for i in range(1, 251):
    prod, cat, precio, costo = random.choice(productos)
    cantidad = random.randint(1, 5)
    fecha = (fecha_base + timedelta(days=random.randint(0, 320))).strftime("%Y-%m-%d")
    region = random.choice(regiones)
    # Inyectamos ruido intencional para demostrar limpieza ETL:
    if i % 25 == 0:
        cantidad = -1  # Dato corrupto
    registros.append({
        "id_transaccion": f"TRX-{1000 + i}",
        "fecha": fecha,
        "producto": f"  {prod}  " if i % 10 == 0 else prod,  # Espacios extra
        "categoria": cat,
        "region": region,
        "cantidad": cantidad,
        "precio_unitario": precio,
        "costo_unitario": costo
    })

# Duplicamos 5 filas intencionalmente
registros.extend(registros[:5])
df_raw = pd.DataFrame(registros)
df_raw.to_csv("raw_ventas_sucias.csv", index=False)
print(f"📥 [EXTRACT] Registros crudos extraídos: {len(df_raw)}")

# ==========================================
# 2. TRANSFORM (Limpieza, reglas de negocio y KPIs con Pandas)
# ==========================================
df = df_raw.copy()

# Eliminar duplicados exactos
df = df.drop_duplicates(subset=["id_transaccion"])

# Normalizar textos
df["producto"] = df["producto"].str.strip()

# Imputar valores nulos en región
df["region"] = df["region"].fillna("Sin Especificar")

# Filtrar transacciones inválidas (cantidad <= 0)
df = df[df["cantidad"] > 0]

# Parseo de fechas y columnas temporales para BI
df["fecha"] = pd.to_datetime(df["fecha"])
df["anio_mes"] = df["fecha"].dt.to_period("M").astype(str)

# Cálculo de métricas financieras
df["ingreso_total"] = df["cantidad"] * df["precio_unitario"]
df["costo_total"] = df["cantidad"] * df["costo_unitario"]
df["ganancia_neta"] = df["ingreso_total"] - df["costo_total"]
df["margen_porcentaje"] = ((df["ganancia_neta"] / df["ingreso_total"]) * 100).round(2)

print(f"🧹 [TRANSFORM] Registros limpios y validados: {len(df)}")

# ==========================================
# 3. LOAD (Carga en SQLite Data Warehouse & Exportación BI)
# ==========================================
conn = sqlite3.connect("devs_analytics.db")

# Tabla de hechos limpia
df.to_sql("fact_ventas", conn, if_exists="replace", index=False)

# Vista SQL agregada lista para Power BI
query_resumen = """
CREATE VIEW IF NOT EXISTS vw_kpis_categoria AS
SELECT 
    categoria,
    COUNT(id_transaccion) AS total_operaciones,
    SUM(cantidad) AS unidades_vendidas,
    ROUND(SUM(ingreso_total), 2) AS ingresos_usd,
    ROUND(SUM(ganancia_neta), 2) AS ganancia_neta_usd,
    ROUND(AVG(margen_porcentaje), 2) AS margen_promedio_pct
FROM fact_ventas
GROUP BY categoria
ORDER BY ganancia_neta_usd DESC;
"""
conn.execute("DROP VIEW IF EXISTS vw_kpis_categoria;")
conn.execute(query_resumen)

# Exportar dataset limpio listo para consumo directo en Power BI
df.to_csv("clean_ventas_powerbi.csv", index=False)

# Mostrar resumen ejecutivo en consola
resumen_df = pd.read_sql("SELECT * FROM vw_kpis_categoria", conn)
conn.close()

print("\n📊 [LOAD] Resumen Ejecutivo cargado en SQLite (vw_kpis_categoria):")
print(resumen_df.to_string(index=False))
print("\n✅ Pipeline finalizado: 'devs_analytics.db' y 'clean_ventas_powerbi.csv' generados.")