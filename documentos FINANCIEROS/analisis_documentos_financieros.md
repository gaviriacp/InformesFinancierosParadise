# Análisis de documentos financieros

## Alcance revisado
Se analizaron los documentos existentes en la carpeta [documentos FINANCIEROS](documentos%20FINANCIEROS), incluyendo subcarpetas de 2025 y 2026.

## Documentos detectados
- 2025: balances mensuales y estados de resultados (PYG) por mes.
- 2026: balances mensuales y estados de resultados (PYG) por mes.
- Subcarpetas de mensual: documentos mensuales adicionales para 2025 y 2026.

## Resumen general
- El conjunto está compuesto por reportes financieros mensuales de tipo balance y PYG.
- Los documentos de PYG muestran una estructura consistente: ingresos operacionales, costo de ventas, utilidad bruta, gastos operacionales, utilidad operacional y otros gastos/ingresos.
- Los documentos de balance están presentes en la estructura, pero su extracción textual no devolvió valores numéricos claros con el parser actual, por lo que el análisis cuantitativo se centró en los PYG que sí pudieron procesarse de forma más estable.

## Patrones observados en los PYG procesados
- Los reportes muestran utilidades operacionales positivas en los meses analizados.
- Los gastos operacionales son un componente dominante del resultado mensual.
- El costo de ventas y los gastos operacionales son las partidas que más influyen en la variación del desempeño mensual.
- La estructura de los informes es homogénea entre los meses, lo que facilita comparaciones futuras.

## Hallazgos por periodo
### 2025
- Se identificaron reportes mensuales de PYG desde enero hasta diciembre.
- Los informes evidencian desempeño operativo mensual con utilidad operacional positiva en los meses procesados.

### 2026
- Se identificaron reportes mensuales de PYG desde enero hasta mayo en la carpeta raíz y documentos adicionales en subcarpetas mensuales.
- Los reportes muestran continuidad del patrón operativo observado en 2025, con influencia significativa de costos y gastos operacionales.

## Recomendación
Para obtener un análisis financiero más profundo y preciso, conviene:
1. Extraer los datos de los balances con una herramienta OCR o PDF más robusta.
2. Estandarizar los nombres de archivos y la estructura de carpetas.
3. Consolidar los montos en una tabla de comparación mensual para 2025 y 2026.
