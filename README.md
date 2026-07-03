# Dashboard: Precios Canasta Básica - Eje Cafetero

## Archivos
- `app.py` → código del dashboard.
- `requirements.txt` → librerías necesarias.
- `Historico_de_Precios_Productos_de_la_Canasta_Familiar_RAP_Eje_Cafetero_20260701.xlsx` → datos.

Los tres archivos deben estar en la **misma carpeta**.

## Cómo ejecutarlo (paso a paso)

1. Abre una terminal en la carpeta del proyecto.
2. Instala las librerías (solo la primera vez):
   ```
   pip install -r requirements.txt
   ```
3. Ejecuta la app:
   ```
   streamlit run app.py
   ```
4. Se abrirá una pestaña en tu navegador (usualmente `http://localhost:8501`).

## Qué incluye el dashboard

**Filtros (barra lateral, se pueden combinar):**
- Ciudad
- Categoría de producto
- Rango de fechas

**Indicadores (KPIs):** registros filtrados, precio medio general, producto más caro en promedio, número de ciudades.

**Gráficos (se actualizan automáticamente con los filtros):**
1. Tendencia del precio medio mensual
2. Top 10 productos más registrados (pastel)
3. Precio medio por ciudad
4. Precio medio por categoría y ciudad (barras apiladas)
5. Dispersión precio mínimo vs. máximo
6. Top 10 productos más costosos según los filtros aplicados

También hay una tabla desplegable al final con los datos filtrados, por si quieres revisarlos o exportarlos.

## Ideas para ampliarlo (opcional, para nota extra)
- Agregar un filtro de "Producto" específico para ver su evolución en el tiempo.
- Comparar dos ciudades lado a lado.
- Descargar los datos filtrados como CSV con `st.download_button`.
- Cambiar los gráficos de Plotly por otros tipos (boxplot, treemap, etc.).
