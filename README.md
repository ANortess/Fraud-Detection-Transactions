# 🕵️‍♂️ Sistema Inteligente de Detección y Análisis de Fraude Bancario

## 1) Objetivo
El objetivo principal de este proyecto es diseñar y automatizar un pipeline de datos integral capaz de procesar e interconectar múltiples fuentes de información financiera. A través de este flujo modular, se busca analizar a fondo los patrones de consumo de los usuarios, evaluar la solidez de los límites de crédito frente a posibles anomalías transaccionales, y detectar con precisión las franjas horarias y sectores comerciales más vulnerables. 

Asimismo, el proyecto tiene un fuerte enfoque forense orientado a la ciberseguridad bancaria, utilizando el análisis relacional y la teoría de grafos para destapar estructuras organizadas de fraude internacional, identificar técnicas de blanqueo de capitales y rastrear redes criminales distribuidas en cuentas puente ("mulas" y "cerebros"). Todo esto con el fin de transformar datos masivos y desordenados en alertas accionables y estrategias de mitigación de riesgos para la entidad.

**Evolución y Escalabilidad Futura:**
Esta infraestructura de datos ha sido estructurada de manera modular para servir como cimiento en futuras fases del proyecto. De cara a los próximos desarrollos, el objetivo es:
1. **Machine Learning:** Alimentar modelos predictivos y algoritmos de clasificación en tiempo real para predecir si una transacción es fraudulenta antes de que sea autorizada.
2. **Power BI:** Conectar el repositorio de resultados limpios a un cuadro de mando interactivo que permita a los equipos de riesgos monitorizar los indicadores clave y las redes de fraude de forma visual y dinámica.

## 2) Dataset
- **Fuente:** [Kaggle - Fraud Detection Dataset (1M Transactions)](https://www.kaggle.com/datasets/sergionefedov/fraud-detection-1m-transactions-7-fraud-types)
- **Archivos y dimensiones:**
  - `transactions.csv`: 1.000.000 filas (La tabla principal de compras/transacciones).
  - `account_profiles.csv`: 50.000 perfiles(filas) junto con el límite de crédito.
  - `network_edges.csv`: 7411 filas de enlaces y relaciones entre cuentas vinculadas.
  - `fraud_patterns.csv`: 8 filas que representan un diccionario con las descripciones de los tipos de estafas.
  - `time_series_stats.csv`: 26280 métricas temporales agregadas por cuenta.
- **Volumen Total Procesado:** 1.083.699 filas analizadas y cruzadas en el pipeline.
- **Variables clave:** `transaction_id`, `account_id`, `amount`, `is_fraud`, `merchant_country`, `merchant_category`, `fraud_pattern`, `ring_id`, `shared_type` ...

## 3) Preguntas
- **Q1:** ¿A qué horas y en qué comercios se concentra más el fraude?
- **Q2:** ¿Habrán compras que superan el límite de la tarjeta?
- **Q3:** ¿Cómo podemos pillar redes de cuentas que lavan dinero?
- **Q4:** ¿Qué países sufren las mayores pérdidas por robos?
- **Q5:** ¿Qué tipos de cliente son el objetivo principal de los estafadores?

## 4) Data issues & fixes
- **Fechas corruptas** $\rightarrow$ El campo `timestamp` se transformaba en tipo objeto/texto tras los procesos de cruce (`merge`). Se forzó su conversión mediante `pd.to_datetime()` con `errors='coerce'` para poder extraer con éxito la hora exacta del día.
- **Avisos por desuso en gráficos (`FutureWarning`)** $\rightarrow$ Las versiones modernas de Seaborn exigen asignar la variable del eje al parámetro `hue` al usar paletas de colores fijas. Se corrigió añadiendo `hue` y desactivando las leyendas duplicadas con `legend=False`.
- **Emojis corruptos en las fuentes del sistema (`UserWarning`)** $\rightarrow$ La tipografía por defecto de Matplotlib (`DejaVu Sans`) no es capaz de renderizar emojis (como 📊 o 🕵️‍♂️) en los títulos de los gráficos guardados. Se eliminaron los emojis de los strings de `plt.title()` para limpiar la terminal y mantener los reportes profesionales.

## 5) Pipeline
El proyecto ejecuta un pipeline de datos automatizado de extremo a extremo administrado por el archivo central `main.py`. El flujo se divide en las siguientes etapas secuenciales:

1. **Carga e Ingesta (`data/original/`)**: Se importan los archivos CSV originales (importar/exportar) en `src/io.py`.
2. **Fase de Degradación (`data/raw/`)**: Las transacciones originales pasan por el módulo `src/rawing.py` para simular un entorno de datos reales desordenados o "sucios", exportando el resultado intermedio a `transactions_raw.csv`.
3. **Limpieza y Control de Calidad (`data/clean/`)**: El script `src/cleaning.py` unifica las tablas degradadas, procesa nulos, corrige anomalías de tipos y genera un reporte de auditoría visual en la consola (Quality Control Report). Las tablas limpias y listas se almacenan en `data/clean/`.
4. **Fase 1: Feature Engineering (`src/results/tables/`)**: El script procesa en paralelo 9 transformaciones lógicas complejas utilizando agrupaciones y funciones del módulo `src/features.py` y `src/utils.py`, guardando 9 reportes resumidos en formato `.csv`.
5. **Fase 2: Visualización Avanzada (`src/results/viz/`)**: Tomando las tablas del paso anterior, el módulo `src/viz.py` renderiza, formatea los ejes y exporta 9 gráficos estadísticos e históricos de alta resolución en formato `.png`.

---

## 6) Hallazgos

### 🛒 1. Transacciones por Categoría de Comercio (Entre Semana vs. Fin de Semana)
- **Consumo Esencial a la Cabeza:** Las categorías de gasto diario y primera necesidad como *Grocery* (Supermercados), *Online Retail* (Compras web) y *Restaurant* lideran por completo el volumen de transacciones. Son el motor principal de la actividad comercial de los usuarios.
- **Proporción Temporal Constante:** Aunque las barras de lunes a viernes son lógicamente más altas porque abarcan 5 días frente a los 2 del fin de semana, la proporción interna se mantiene muy estable en casi todos los comercios. El consumo sigue un ritmo natural y predecible.
- **Sectores Críticos para el Fraude Oculto:** Categorías con menor volumen pero con transacciones irreversibles o digitales como *Money_Transfer*, *Crypto* y *Electronics* requieren especial atención. Aunque registran menos operaciones, suelen ser los canales favoritos de los estafadores para blanquear capitales rápidamente sin levantar sospechas.
- 👉 **Gráfico de referencia:** `src/results/viz/spending_by_account_type.png`

### 📅 2. Densidad de Transacciones por Día y Hora
- **Operativa Homogénea e Ininterrumpida:** A diferencia del fraude (donde la madrugada es el caos), el volumen total de transacciones globales se mantiene increíblemente estable. Prácticamente todas las celdas del mapa de calor se mueven en un rango muy cerrado entre las 5.700 y las 6.100 transacciones por hora, sin importar el día o la franja horaria.
- **Picos de Actividad Discretos:** Los tonos más oscuros y rojizos (valores > 6.100) marcan momentos de máxima concurrencia comercial, como los lunes a las 11:00 o los sábados a las 04:00 y las 15:00. Estos puntos críticos representan los momentos donde los sistemas de autorización del banco soportan la mayor carga de estrés.
- 👉 **Gráfico de referencia:** `src/results/viz/transaction_density_heatmap.png`

### 📉 3. Pérdidas Financieras Totales por País del Comercio (Solo Fraude)
- **La Sangría Financiera de Estados Unidos (US):** El mercado estadounidense no solo corona en gasto total, sino que es el epicentro del crimen financiero en la entidad, acumulando **más de 5.2 millones de euros robados**. Esta cifra triplica la suma de todos los demás países combinados, lo que exige priorizar de inmediato los cortafuegos y bloqueos en pasarelas de pago de EE. UU.
- **El Bloque de Pérdidas Secundarias:** Países como Canadá (CA), Australia (AU), Reino Unido (GB), Alemania (DE) y Francia (FR) muestran un nivel de pérdidas muy homogéneo, manteniéndose todos peligrosamente cerca de la barrera de **1 millón de euros robados** por territorio.
- **Fugas de Capital en Mercados Emergentes:** Aunque países como México (MX), Brasil (BR) o Nigeria (NG) registran barras más bajas (entorno a los 500.000 €), son puntos críticos ya que el volumen de operaciones legítimas es menor, indicando que el valor medio de cada fraude individual es alarmantemente alto.
- 👉 **Gráfico de referencia:** `src/results/viz/fraud_by_country_loss.png`

### 🌍 4. Distribución del Gasto Total por País del Comercio
- **Dominio Absoluto de Estados Unidos (US):** El mercado estadounidense corona indiscutiblemente la actividad financiera con el **69.43%** del dinero total gastado. Al ser el núcleo principal de las transacciones, cualquier regla de prevención de fraude implementada aquí tendrá un impacto masivo en el negocio.
- **Fragmentación Global:** El resto del capital se distribuye de manera muy equitativa entre potencias secundarias como Canadá (CA), Reino Unido (GB), Francia (FR) y Alemania (DE), manteniéndose todas en un rango muy estrecho del ~4%. La porción de *Others* (14.20%) demuestra el acierto de agrupar los datos para mantener el análisis limpio y legible.
- 👉 **Gráfico de referencia:** `src/results/viz/spending_share_by_country_donut.png`

### 🏦 5. Dinero Total Gastado por Tipo de Cuenta
- **Liderazgo Absoluto de Cuentas Personal:** Las cuentas tipo *Personal* son el motor indiscutible de la entidad, acumulando más de **129 millones de euros** en gasto. Al concentrar el mayor volumen de transacciones de la plataforma, este segmento es el más expuesto a fraudes masivos y repetitivos (como el robo de credenciales de tarjetas).
- **El Valor de Business y Premium:** Las cuentas *Business* (36.4M €) y *Premium* (18M €) mueven menos dinero en total, pero su riesgo es unitario. Al tener menos usuarios con presupuestos individuales más altos, un solo fraude exitoso en una cuenta de este tipo puede causar un impacto económico devastador para el banco.
- 👉 **Gráfico de referencia:** `src/results/viz/spending_by_account_type.png`

### 📊 6. Distribución de Clientes por Perfil de Gasto
- **Dominio Absoluto de Gastadores Bajos (Low Spenders):** Tres de cada cuatro clientes (**76.05%**) pertenecen a esta categoría. Representan la gran masa de usuarios comunes que utilizan la tarjeta de forma habitual para compras cotidianas y de bajo valor.
- **La Curva de Distribución Natural:** A medida que aumenta el nivel de gasto, la cantidad de clientes cae drásticamente (*Moderate Spender* con 18.75% y *High Spender* con 4.58%). Es el comportamiento estadístico esperado en cualquier entidad bancaria de consumo minorista.
- **Clientes VIP / "Top Spenders" (0.42%):** Representan un porcentaje mínimo de la base, pero suelen ser el objetivo principal de los estafadores. Debido a que manejan grandes volúmenes de dinero, cualquier ataque fraudulento exitoso contra un perfil de esta categoría generaría un impacto económico muy grave para el banco.
- 👉 **Gráfico de referencia:** `src/results/viz/customer_distribution_by_profile.png`

### 💳 7. Límite de Crédito vs. Importe de la Transacción
- **La "Pendiente Descendente" (El patrón principal):** Sorprendentemente, a mayor límite de crédito, las transacciones se vuelven más pequeñas y estables (la masa de puntos baja y se aplana a partir de los 20.000 €). Esto sugiere que las tarjetas con límites muy altos corresponden a clientes corporativos o perfiles premium que usan la tarjeta para gastos recurrentes controlados, no para grandes compras impulsivas.
- **La Zona Crítica de Fraude (Arriba a la izquierda):** El verdadero peligro está acumulado en los límites bajos (entre 1.000 € y 10.000 €). Vemos puntos sueltos que se disparan brutalmente hasta los 25.000 € en tarjetas con límites pequeños. Esto es una anomalía financiera total (sobrepasar el límite concedido) y suele indicar **ataques de sobregiro, fallos en el sistema de autorización o fraude masivo** antes de que el banco actualice el saldo.
- **Concentración en la Base:** La inmensa mayoría de los puntos están comprimidos por debajo de los 5.000 €, representando el uso normal, cotidiano y legítimo del día a día de los usuarios.
- 👉 **Gráfico de referencia:** `src/results/viz/credit_limit_vs_amount_scatter.png`

### 🕒 8. Análisis de Patrones de Fraude por Hora del Día
- **El "Festín" Nocturno (22:00 a 05:00):** Las estafas se disparan brutalmente de madrugada, registrando el pico más alto a las **02:00 y 03:00 am**. Los delincuentes aprovechan que las víctimas están durmiendo (tardarán horas en ver los avisos del banco) y que los equipos de seguridad humana operan bajo mínimos.
- **El Rey de la Noche:** El fraude online (*Card Not Present*) es el mecanismo predominante en estas franjas debido a su rapidez y a que no requiere interacción física ni desplazamiento por parte del atacante.
- **La "Calma" Diurna (06:00 a 21:00):** Durante el día el fraude cae a la mitad. Los estafadores se frenan porque el usuario detecta el cargo al instante (notificaciones móviles) y puede alertar y bloquear el producto financiero de inmediato.
- 👉 **Gráfico de referencia:** `src/results/viz/fraud_patterns_by_hour.png`

### 🕵️‍♂️ 9. Conexiones de Red y Fraude (Análisis de Relaciones)
- **Estructura "Mula y Cerebro" (Burbujas Grandes):** Las burbujas de gran tamaño situadas en los extremos de los ejes delatan una enorme disparidad de gasto (una cuenta gasta casi 35.000 € mientras su vinculada apenas supera los 1.000 €). Este desequilibrio es un patrón típico de redes de lavado de dinero, donde una cuenta central acumula los fondos usando cuentas satélite.
- **Alertas Transfronterizas (Puntos Azules):** Los puntos azules marcan cuentas conectadas que operan en países diferentes. Ver burbujas azules en zonas de alto gasto (como la cercana a los 30.000 €) es una alerta roja de fraude internacional o de suplantación de identidad para evadir controles locales.
- **Comportamiento Normal (Zona de Origen):** La gran concentración de puntos pequeños pegados a la diagonal gris representa el comportamiento legítimo: cuentas conectadas en el mismo país que manejan montos bajos y similares.
- 👉 **Gráfico de referencia:** `src/results/viz/network_fraud_behavior_bubble.png`

---

## 7) Estructura del proyecto
El proyecto está completamente modularizado para cumplir con las buenas prácticas de desarrollo de software (DRY y legibilidad):
- `src/cleaning.py`: Orquesta la limpieza inicial, control de nulos y tipado estricto de las tablas base.
- `src/features.py`: Procesa las agregaciones lógicas complejas y genera las tablas de métricas en `src/results/tables/`.
- `src/viz.py`: Renderiza y exporta las visualizaciones estadísticas en alta resolución a `src/results/viz/`.
- `src/utils.py`: Contiene la lógica reutilizable.
- `main.py`: Script unificado que actúa como orquestador general end-to-end.

## 8) Cómo ejecutar
Para clonar y poner en marcha este pipeline en tu entorno local, sigue estos pasos:

1. Instalar las dependencias requeridas en tu entorno virtual:
   ```bash
   pip install -r requirements.txt
2. Ejecutar pipeline:
   ```bash
   python main.py
3. (Opcional). Abrir y ejecutar: `notebooks/eda.ipynb`