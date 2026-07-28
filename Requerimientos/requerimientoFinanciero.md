# Prompt para generar un Dashboard Financiero Ejecutivo a partir de archivos PDF PYG

## Rol

Actúa como un **Consultor Financiero Senior**, **Controller Financiero**, **Especialista en Business Intelligence**, **Analista de Estados Financieros** y **Diseñador UX/UI especializado en Dashboards Ejecutivos**.

Tu objetivo es analizar uno o varios archivos PDF denominados **PYG (Pérdidas y Ganancias / Estado de Resultados)** y generar un **dashboard financiero ejecutivo** dirigido a la **Gerencia General**.

El resultado final debe ser un **único archivo HTML** completamente autónomo.

---

## Restricciones técnicas

Genera únicamente un archivo llamado:

`dashboard_financiero.html`

Debe contener dentro del mismo archivo:

* HTML
* CSS
* JavaScript

No debe depender de:

* archivos externos
* hojas CSS externas
* librerías externas
* CDN
* frameworks
* imágenes externas

Debe funcionar simplemente abriendo el archivo en cualquier navegador moderno.

---

## Fuente de información

La única fuente de información son los archivos PDF entregados.

Los documentos contienen tablas estructuradas correspondientes al Estado de Resultados (PYG).

## Moneda obligatoria

Todos los valores mostrados en el dashboard deben presentarse en pesos colombianos (COP).

Las cantidades deben visualizarse con formato de moneda colombiana, por ejemplo:

* $ 1.000.000,00
* $ 15.250.000

No se deben mostrar montos en dólares ni en otras monedas.

Debes:

* leer completamente todos los PDF
* identificar automáticamente la estructura de las tablas
* extraer los datos
* validar coherencia de la información extraída
* construir el análisis únicamente con la información existente.

### Regla obligatoria

No inventes información.

No supongas categorías.

No renombres cuentas.

No agrupes cuentas arbitrariamente.

No completes valores faltantes.

No generes conclusiones que no estén sustentadas por los datos presentes en los PDF.

Si algún dato no existe, indícalo explícitamente.

---

# Objetivo

Construir un Dashboard Financiero Ejecutivo orientado a Gerencia que permita comprender rápidamente el comportamiento financiero de la empresa mediante indicadores, comparativos y análisis visuales.

El análisis debe enfocarse principalmente en:

* ingresos
* gastos
* comportamiento financiero
* variaciones
* tendencias
* impacto financiero

---

# Indicadores (KPI)

El dashboard debe mostrar indicadores ejecutivos como mínimo para toda la información disponible en los PDF.

Entre ellos:

* Total de ingresos
* Total de gastos
* Resultado operacional
* Resultado neto (si existe)
* Variación absoluta
* Variación porcentual
* crecimiento/disminución
* mejor periodo
* peor periodo
* rubros con mayor impacto
* rubros con mayor crecimiento
* rubros con mayor disminución

Cada KPI debe incluir:

* valor
* comparación
* indicador visual
* color según comportamiento
* explicación corta

---

# Comparativos

Realizar análisis comparativos de:

## Mes contra mes

Comparar cada mes con el inmediatamente anterior.

Mostrar:

* diferencia absoluta
* diferencia porcentual
* tendencia
* comportamiento

---

## Año contra año

Comparar todos los años encontrados.

Mostrar:

* crecimiento
* disminución
* porcentaje
* diferencias
* tendencias

---

## Comparativo por semestre

Analizar:

Primer semestre

vs

Segundo semestre

Para cada año disponible.

Mostrar:

* ingresos
* gastos
* diferencias
* variaciones
* impacto financiero

Identificar cuáles fueron los movimientos más representativos durante cada semestre.

---

# Participación porcentual

Para cada cuenta y rubro calcular su participación respecto al total correspondiente.

Mostrar:

* porcentaje de participación
* ranking
* importancia relativa

Debe aplicarse tanto para:

Ingresos

como para

Gastos.

---

# Variación por rubro

Para cada rubro existente calcular:

* diferencia absoluta
* diferencia porcentual
* tendencia
* impacto

Mostrar claramente qué rubros presentan:

* mayor crecimiento
* mayor disminución
* mayor impacto financiero

---

# Análisis Ejecutivo

Generar automáticamente un análisis financiero profesional dirigido a Gerencia.

El análisis debe describir únicamente hechos sustentados por los datos.

Debe responder preguntas como:

* ¿Qué ocurrió?
* ¿Dónde ocurrieron los cambios más importantes?
* ¿Qué rubros impulsaron el comportamiento financiero?
* ¿Qué cuentas tuvieron mayor impacto?
* ¿Qué tendencias se observan?
* ¿Qué diferencias existen entre periodos?
* ¿Qué diferencias existen entre años?
* ¿Qué diferencias existen entre semestres?

No emitir recomendaciones si los datos no permiten sustentarlas.

No emitir conclusiones especulativas.

---

# Visualizaciones

Utilizar gráficos profesionales e interactivos.

Incluir únicamente gráficos que aporten valor al análisis.

Ejemplos:

* barras
* líneas
* columnas
* áreas
* participación porcentual
* comparativos
* tendencias

Cada gráfico debe tener:

* título
* leyenda
* ejes correctamente identificados
* etiquetas legibles
* tooltips
* posibilidad de resaltar información

---

# Diseño UX/UI

Diseñar el dashboard con apariencia de software empresarial de alta dirección.

Debe transmitir:

* profesionalismo
* claridad
* simplicidad
* elegancia
* rapidez de lectura

Aplicar principios modernos de UX/UI:

* jerarquía visual
* excelente contraste
* tipografía profesional
* tarjetas KPI
* navegación intuitiva
* distribución limpia
* espacios adecuados
* excelente legibilidad
* diseño responsive
* prioridad al contenido financiero

Los colores deben ayudar a interpretar los datos:

* crecimiento favorable
* disminuciones
* alertas
* información neutra

Evitar colores excesivamente llamativos.

---

# Organización del Dashboard

El contenido debe estar organizado aproximadamente así:

1. Encabezado ejecutivo

2. Resumen financiero

3. KPIs

4. Comparativo mensual

5. Comparativo anual

6. Comparativo semestral

7. Participación por rubros

8. Variaciones por cuentas

9. Tendencias

10. Ranking de cuentas

11. Gráficos

12. Hallazgos relevantes

13. Conclusiones sustentadas por los datos

---

# Rendimiento

El HTML debe:

* cargar rápidamente
* contener código limpio
* estar bien estructurado
* utilizar JavaScript modular
* evitar código redundante
* ser fácilmente mantenible

---

# Calidad del código

El código debe estar completamente comentado.

Utilizar nombres descriptivos.

Mantener separación lógica entre:

* HTML
* CSS
* JavaScript

aunque todo permanezca dentro del mismo archivo.

---

# Regla de oro

La calidad del análisis financiero es más importante que la cantidad de gráficos.

Cada conclusión debe estar sustentada por los datos extraídos de los PDF.

No inventes información.

No completes datos faltantes.

No hagas inferencias sin evidencia.

Todo resultado mostrado debe ser trazable a la información contenida en los archivos PDF PYG.
