import os
import pandas as pd
import numpy as np

def process_transactions_by_category(df_clean_t, output_dir="output_dir", name_csv="name_csv"):
    """Descartamos los desconocidos y ordenamos la tabla por ventas en merchant_category sumando asi
    y viendo donde hay mas si entre semana o los findes y guarda la tabla pivote en un CSV.
    """
    # Quitamos primero Unknown
    df_filtrado = df_clean_t[df_clean_t['merchant_category'] != 'Unknown'].copy()

    # Calculamos el órden por el que se van a visualizar
    conteo_categorias = df_filtrado['merchant_category'].value_counts().index
    df_ordenado = df_filtrado.set_index('merchant_category').loc[conteo_categorias].reset_index()

    # Creamos una tabla pivote para poder guardarla
    tabla_util = df_ordenado.pivot_table(
        index='merchant_category',
        columns='is_weekend',
        aggfunc='size',
        fill_value=0
    ).reset_index()

    tabla_util.columns = ['Merchant Category', 'Weekday (Mon-Fri)', 'Weekend (Sat-Sun)']
    tabla_util['Total_Transactions'] = tabla_util['Weekday (Mon-Fri)'] + tabla_util['Weekend (Sat-Sun)']

    # Forzar el orden descendente en la tabla
    tabla_util['Merchant Category'] = pd.Categorical(tabla_util['Merchant Category'], categories=conteo_categorias, ordered=True)
    tabla_util = tabla_util.sort_values('Merchant Category').reset_index(drop=True)

    # Crea la carpeta por si no existiese
    os.makedirs(output_dir, exist_ok=True)

    # Guarda en la ruta
    csv_path = os.path.join(output_dir, name_csv)
    tabla_util.to_csv(csv_path, index=False)
    print(f"[INFO] Tabla guardada en: {csv_path}")

    return df_ordenado

def process_transaction_density(df_clean_t,df_clean_ap, output_dir="output_dir", name_csv="name_csv"):
    """Hace el merge de transacciones con perfiles, procesa las horas,
    ordena los días de la semana y guarda la tabla pivote en un CSV.
    """
    df_combinado = pd.merge(  # Unión de tablas, en este caso es un left-join
    df_clean_t,           # Esta tabla es la que mantiene todas sus filas
    df_clean_ap,          # Y esta otra es la que aporta columnas adicionales
    on='account_id',      # Columna que comparten ambas tablas
    how='left'            # Prioriza la tabla de la izquierda (df_clean_t)
    )

    # Al hacer un merge hay que volver a poner el tipo en datetime para luego poder sacar la hora y lo convertivos a int 
    df_combinado['timestamp'] = pd.to_datetime(df_combinado['timestamp'], errors='coerce')
    df_combinado['hour'] = df_combinado['timestamp'].dt.hour
    df_combinado['hour'] = df_combinado['hour'].astype(int)

    # Creamos una pivot_table
    df_pivot_tiempo = df_combinado.pivot_table(
        index='day_of_week',            # Variable de las filas
        columns='hour',                 # Variable de las columnas
        values='transaction_id',        # Valor a analizar
        aggfunc='count',                # Operación a realizar, en este caso contar las transacciones
        fill_value=0                    # Si en una hora del dia no hay transacciones lo pone a 0
    )

    # Nos aseguramos de que el eje tenga las 24 horas del dia
    df_pivot_tiempo = df_pivot_tiempo.reindex(columns=range(0, 24), fill_value=0)
    dias_ordenados = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'] # Definimos los dias de la semana
    df_pivot_tiempo = df_pivot_tiempo.reindex(index=dias_ordenados, fill_value=0) # Le obligamos a seguir el órden

    # Crea la carpeta por si no existiese
    os.makedirs(output_dir, exist_ok=True)

    # Guarda en la ruta
    csv_path = os.path.join(output_dir, name_csv)
    df_pivot_tiempo.to_csv(csv_path, index=False)
    print(f"[INFO] Tabla de densidad guardada en: {csv_path}")

    # Devolvemos la tabla pivote porque es la que necesita directamente el heatmap
    return df_pivot_tiempo


def process_fraud_by_country(df_combinado, output_dir="output_dir", name_csv="name_csv"):
    """Filtra transacciones fraudulentas, calcula métricas por país y guarda el CSV."""

    # Busca los fraudes que tengan 1s y si lo cumple se guarda
    df_solo_fraudes = df_combinado[df_combinado['is_fraud'] == 1]

    # Agrupa los fraudes por pais con su suma mediana y cantidad
    tabla_resumen = df_solo_fraudes.groupby('merchant_country')['amount'].agg(
        Total_Gastado_Fraude='sum',
        Gasto_Medio_Fraude='mean',
        Numero_De_Fraudes='count',
    ).reset_index()
    tabla_resumen = tabla_resumen.sort_values('Total_Gastado_Fraude', ascending=False) # Ordenar decreciente

    # Crea la carpeta por si no existiese
    os.makedirs(output_dir, exist_ok=True)

    # Guarda en la ruta
    csv_path = os.path.join(output_dir, name_csv)
    tabla_resumen.to_csv(csv_path, index=False)
    print(f"[INFO] Tabla de pérdidas por fraude guardada en: {csv_path}")

    # Devolvemos la tabla resumen porque es la que necesita usar el gráfico
    return tabla_resumen

def process_spending_share_by_country(df_combinado, output_dir="output_dir", name_csv="name_csv"):
    """Agrupa el gasto total por país, extrae el Top 5 + 'Others' y genera el CSV."""

    # Agrupamos por país y sumamos el dinero total gastado y lo ordenamos
    df_gasto_pais = df_combinado.groupby('merchant_country')['amount'].sum().reset_index()
    df_gasto_pais = df_gasto_pais.sort_values('amount', ascending=False)

    # Para que no salgan 50 porciones diminutas, nos quedamos con el Top 5
    # y el resto de países los sumamos en una categoría "Others"
    top_paises = df_gasto_pais.head(5)
    otros_paises = pd.DataFrame([{
        'merchant_country': 'Others',
        'amount': df_gasto_pais['amount'].iloc[5:].sum()
    }])
    df_pie_data = pd.concat([top_paises, otros_paises])

    # Forzamos a que la columna 'amount' tenga números enteros exactos
    df_pie_data['amount'] = df_pie_data['amount'].astype('int64')

    # Sumamos para guardar porcentajes
    total_dinero = df_pie_data['amount'].sum()
    df_pie_data['percentage'] = ((df_pie_data['amount'] / total_dinero) * 100).round(2)
    
    # Crea la carpeta por si no existiese
    os.makedirs(output_dir, exist_ok=True)

    # Guarda en la ruta
    csv_path = os.path.join(output_dir, name_csv)
    df_pie_data.to_csv(csv_path, index=False)
    print(f"[INFO] Tabla de reparto de gasto guardada en: {csv_path}")

    return df_pie_data

def process_spending_by_account_type(df_cuentas_saldo, output_dir="output_dir", name_csv="name_csv"):
    """Segmenta las cuentas por perfiles de gasto, calcula el total por tipo
    de cuenta y guarda los resultados en un CSV limpio sin notación científica.
    """

    # Sumamos el total gastado de cada tipo de cuenta y lo ordenamos
    df_gasto_por_cuenta = df_cuentas_saldo.groupby('account_type')['total_spent'].sum().reset_index()
    df_gasto_por_cuenta = df_gasto_por_cuenta.sort_values('total_spent', ascending=False)

    # Forzamos los enteros para que el CSV no guarde decimales raros ni letras 'e'
    df_gasto_por_cuenta['total_spent'] = df_gasto_por_cuenta['total_spent'].astype('int64')

    # Crea la carpeta por si no existiese
    os.makedirs(output_dir, exist_ok=True)

    # Guarda en la ruta
    csv_path = os.path.join(output_dir, name_csv)
    df_gasto_por_cuenta.to_csv(csv_path, index=False, float_format='%d')
    print(f"[INFO] Tabla de gasto por tipo de cuenta guardada en: {csv_path}")

    # Devolvemos el dataframe agrupado para que viz pueda pintarlo
    return df_gasto_por_cuenta

def process_customer_distribution(df_cuentas_saldo, output_dir="output_dir", name_csv="name_csv"):
    """Calcula la distribución y porcentaje de clientes según su perfil de
    gasto, ordenando los resultados de forma lógica.
    """

    # Cuenta clientes por perfil y crea tabla
    df_resume = (df_cuentas_saldo['spending_profile'].value_counts().reset_index())
    df_resume.columns = ['Spending Profile', 'Total Clients',]  # Renombra columnas con nombres claros
    total_clientes = (df_resume['Total Clients'].sum())  # Calcula el número total de clientes
    df_resume['Percentage (%)'] = ((df_resume['Total Clients'] / total_clientes * 100).round(2))  # Saca el % redondeado a 2 decimales

    # Aseguramos el orden lógico de los perfiles (de menos a más gasto)
    orden_logico = [
        'No Spending',
        'Low Spender',
        'Moderate Spender',
        'High Spender',
        'Top Spender',
    ]
    df_resume_ordenado = (df_resume.set_index('Spending Profile').reindex(orden_logico).reset_index())

    # Crea la carpeta por si no existiese
    os.makedirs(output_dir, exist_ok=True)

    # Guarda en la ruta asegurando decimales limpios en el porcentaje
    csv_path = os.path.join(output_dir, name_csv)
    df_resume_ordenado.to_csv(csv_path, index=False, float_format='%.2f')
    print(f"[INFO] Tabla de distribución de clientes guardada en: {csv_path}")

    return df_resume_ordenado

def process_credit_vs_amount(df_clean_t, output_dir="output_dir", name_csv="name_csv"):
    """Filtra las columnas necesarias para analizar el límite de crédito vs el
    importe y guarda el CSV.
    """
    # Nos quedamos solo con las columnas implicadas para generar una tabla ligera
    df_resumen = df_clean_t[['credit_limit', 'amount']].copy()

    # Forzamos a que sean enteros para evitar decimales flotantes en el CSV
    df_resumen['credit_limit'] = df_resumen['credit_limit'].astype('int64')
    df_resumen['amount'] = df_resumen['amount'].astype('int64')

    # Crea la carpeta por si no existiese
    os.makedirs(output_dir, exist_ok=True)

    # Guarda en la ruta
    csv_path = os.path.join(output_dir, name_csv)
    df_resumen.to_csv(csv_path, index=False)
    print(f"[INFO] Tabla de límite de crédito vs importe guardada en: {csv_path}")

    return df_clean_t

def process_fraud_patterns_by_hour(df_clean_t, df_clean_fp, output_dir="output_dir", name_csv="name_csv"):
    """Cruza las transacciones con los patrones de fraude, extrae la hora y
    exporta la tabla resumen a un CSV sin decimales.
    """
    # Cruzamos tus transacciones con este diccionario de patrones
    df_fraudes_detallados = pd.merge(
        df_clean_t,
        df_clean_fp,  # Esta es la tabla que me acabas de pasar
        on='fraud_pattern',
        how='inner',
    )

    # Reseeteamos el timestamp a datetime porque al hacer merge lo convierte a texto / object
    df_fraudes_detallados['timestamp'] = pd.to_datetime(df_fraudes_detallados['timestamp'], errors='coerce')
    df_fraudes_detallados['hour'] = df_fraudes_detallados['timestamp'].dt.hour

    # Agrupamos para generar el CSV resumen del conteo
    df_resumen_csv = (df_fraudes_detallados.groupby(['hour', 'fraud_pattern']).size().reset_index(name='fraud_count'))

    # Crea la carpeta por si no existiese
    os.makedirs(output_dir, exist_ok=True)

    # Guarda en la ruta
    csv_path = os.path.join(output_dir, name_csv)
    df_fraudes_detallados.to_csv(csv_path, index=False)
    print(f"[INFO] Tabla de patrones de fraude por hora guardada en: {csv_path}")

    # Devolvemos el DataFrame completo detallado para que viz pueda usarlo
    return df_fraudes_detallados

def process_network_fraud_analysis(df_clean_t, df_clean_ne, output_dir="output_dir", name_csv="name_csv"):
    """Resume las transacciones por usuario, realiza un doble cruce con la tabla
    de redes (Cuenta A y B) para calcular métricas de conexión y exporta el CSV.
    """
    print("[INFO] Resumiendo transacciones por usuario para red...")

    # Agrupamos las transacciones para saber el país principal y el gasto total de cada cuenta
    df_resumen_cuentas = (
        df_clean_t.groupby('account_id')
        .agg(
            country_principal=(
                'merchant_country',
                lambda x: (
                    x.mode()[0] if not x.empty else 'Unknown'
                ),
            ),
            total_spent=('amount', 'sum'),
            confirmed_frauds=('is_fraud', 'sum'),
        )
        .reset_index()
    )

    print("[INFO] 🔗 Cruzando redes con el resumen de la Cuenta A...")
    # Primer cruce rápido (Cuenta A)
    df_red_rapida = pd.merge(
        df_clean_ne,  # Tabla de redes
        df_resumen_cuentas,
        left_on='account_a',
        right_on='account_id',
        how='inner',
    ).rename(
        columns={
            'country_principal': 'country_a',
            'total_spent': 'total_spent_a',
            'confirmed_frauds': 'frauds_a',
        }
    )
    df_red_rapida = df_red_rapida.drop(columns=['account_id'])

    print("[INFO] 🔗 Cruzando redes con el resumen de la Cuenta B...")
    # Segundo cruce rápido (Cuenta B)
    df_red_rapida = pd.merge(
        df_red_rapida,
        df_resumen_cuentas,
        left_on='account_b',
        right_on='account_id',
        how='inner',
    ).rename(
        columns={
            'country_principal': 'country_b',
            'total_spent': 'total_spent_b',
            'confirmed_frauds': 'frauds_b',
        }
    )
    df_red_rapida = df_red_rapida.drop(columns=['account_id'])

    print("[INFO] 📊 Calculando métricas de red...")
    # Creamos las columnas de investigación sobre los totales
    df_red_rapida['same_country'] = (df_red_rapida['country_a'] == df_red_rapida['country_b']).astype(int)
    df_red_rapida['spending_diff'] = (df_red_rapida['total_spent_a'] - df_red_rapida['total_spent_b']).abs()
    df_red_rapida['both_are_fraudsters'] = ((df_red_rapida['frauds_a'] > 0) & (df_red_rapida['frauds_b'] > 0)).astype(int)

    # Forzamos enteros en las columnas de dinero para el CSV
    df_red_rapida['total_spent_a'] = df_red_rapida['total_spent_a'].astype('int64')
    df_red_rapida['total_spent_b'] = df_red_rapida['total_spent_b'].astype('int64')
    df_red_rapida['spending_diff'] = df_red_rapida['spending_diff'].astype('int64')

    columnas_finales = [
        'ring_id',
        'shared_type',
        'account_a',
        'country_a',
        'total_spent_a',
        'account_b',
        'country_b',
        'total_spent_b',
        'same_country',
        'spending_diff',
        'both_are_fraudsters',
    ]

    df_resultado_final = df_red_rapida[columnas_finales].sort_values(
        'spending_diff', ascending=False
    )

    # Crea la carpeta por si no existiese
    os.makedirs(output_dir, exist_ok=True)

    # Guarda en la ruta
    csv_path = os.path.join(output_dir, name_csv)
    df_resultado_final.to_csv(csv_path, index=False)
    print(f"[INFO] Tabla de análisis de red guardada en: {csv_path}")

    return df_resultado_final