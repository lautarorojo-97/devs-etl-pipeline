# 📊 .dEVS Analytics — Pipeline ETL & Data Warehouse SQL

Pipeline automatizado de ingeniería de datos desarrollado en **Python (Pandas & SQLite)** para extraer registros comerciales crudos, aplicar reglas de calidad y limpieza de datos, y alimentar un modelo analítico listo para consumo en **Power BI**.

---

## 🏗️ Arquitectura del Flujo ETL

1. **Extract (`raw_ventas_sucias.csv`):** Ingesta de transacciones crudas con ruido intencional (registros duplicados, valores nulos en regiones, espacios en blanco y cantidades negativas corruptas).
2. **Transform (`Pandas`):**
   - Deduplicación por clave de transacción (`id_transaccion`).
   - Normalización de cadenas de texto e imputación de valores faltantes.
   - Filtrado de integridad de negocio (`cantidad > 0`).
   - Ingeniería de atributos financieros (`ingreso_total`, `costo_total`, `ganancia_neta`, `margen_porcentaje` y agrupación mensual `anio_mes`).
3. **Load (`SQLite` + `Power BI`):**
   - Carga en tabla de hechos `fact_ventas` dentro de `devs_analytics.db`.
   - Creación de vista SQL agregada `vw_kpis_categoria` con métricas ejecutivas por línea de negocio.
   - Exportación de `clean_ventas_powerbi.csv` listo para visualización directa en Power BI.

---

## 📈 Resultados de Ejecución

| Categoría | Operaciones | Unidades | Ingresos (USD) | Ganancia Neta (USD) | Margen Promedio |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Software** | 92 | 275 | $317,500.00 | $216,250.00 | 67.83% |
| **Servicios** | 101 | 318 | $174,600.00 | $118,620.00 | 68.69% |
| **Consultoría** | 47 | 142 | $134,900.00 | $90,880.00 | 67.37% |

---

## 🚀 Cómo ejecutarlo localmente

```bash
pip install -r requirements.txt
python etl_pipeline.py