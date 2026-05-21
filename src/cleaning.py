import pandas as pd
import numpy as np

def total_cleaning(dataset_transactions, dataset_network, dataset_time, dataset_profiles, dataset_patterns):
    # TRANSACTIONS CLEANUP
    data_clean_transactions = dataset_transactions.copy()
    
    if data_clean_transactions.isnull().sum().sum() > 0:
        data_clean_transactions = drop_critical_nulls(data_clean_transactions)
        
    data_clean_transactions = fix_schedule(data_clean_transactions, True)
    
    if data_clean_transactions.isnull().sum().sum() > 0:
        data_clean_transactions = fix_nulls(data_clean_transactions)
        
    data_clean_transactions = fix_float_to_int(data_clean_transactions)
    data_clean_transactions = processed_strings(data_clean_transactions)

    # NETWORK EDGES CLEANUP
    data_clean_network = dataset_network.copy()
    data_clean_network = fix_network_nulls(data_clean_network)

    # TIME SERIES STATS CLEANUP
    data_clean_time = dataset_time.copy()
    data_clean_time = fix_schedule(data_clean_time, False)

    # ACCOUNT PROFILES CLEANUP
    data_clean_profiles = dataset_profiles.copy()
    data_clean_profiles = fix_profiles(data_clean_profiles)

    # =========================================================================
    # SECCIÓN DE CONTROL DE CALIDAD (ASSERTS)
    # =========================================================================
    
    # 1. Control de nulos: Asegurar que NO queda ni un solo NaN en ningún dataset
    assert data_clean_transactions.isnull().sum().sum() == 0, "¡Error! Quedan nulos en el dataset de transacciones."
    assert data_clean_network.isnull().sum().sum() == 0, "¡Error! Quedan nulos en el dataset de redes (network edges)."
    assert data_clean_profiles.isnull().sum().sum() == 0, "¡Error! Quedan nulos en el dataset de perfiles (account profiles)."

    # 2. Control del Target: Comprobar que 'is_fraud' solo tiene valores 0 o 1 (ningún float raro)
    valores_fraud = data_clean_transactions['is_fraud'].unique()
    assert set(valores_fraud).issubset({0, 1}), f"¡Error! 'is_fraud' contiene valores ilegales: {valores_fraud}"

    # 3. Control de enteros: Asegurar que las columnas clave se han convertido a int64
    assert data_clean_transactions['is_weekend'].dtype == 'int64', "¡Error! 'is_weekend' no se convirtió a int64."
    assert data_clean_transactions['mcc_code'].dtype == 'int64', "¡Error! 'mcc_code' no se convirtió a int64."

    # 4. Control de la columna eliminada: Verificar que 'hour_of_day' ya no existe en transacciones ni en tiempo
    assert 'hour_of_day' not in data_clean_transactions.columns, "¡Error! La columna 'hour_of_day' sigue existiendo en transacciones."
    assert 'hour_of_day' not in data_clean_time.columns, "¡Error! La columna 'hour_of_day' sigue existiendo en series temporales."

    # 5. Control de Fechas: Validar que la columna 'timestamp' se ha parseado correctamente a tipo Datetime
    assert pd.api.types.is_datetime64_any_dtype(data_clean_transactions['timestamp']), "¡Error! 'timestamp' en transacciones no es tipo Datetime."

    # 6. Control de consistencia en Redes: Comprobar que el relleno 'No_Ring' ha funcionado y no quedan nulos
    assert (data_clean_network['ring_id'] == 'No_Ring').sum() > 0, "¡Error! No se ha encontrado ninguna fila marcada como 'No_Ring'."

    assert data_clean_transactions['transaction_id'].duplicated().sum() == 0, "¡Error! Se han encontrado duplicados en 'transactions_id' de transactions"
    assert data_clean_profiles['account_id'].duplicated().sum() == 0, "¡Error! Se han encontrado duplicados en 'accounts_id' de account_profiles"

    # =========================================================================
    
    all_datas = [data_clean_transactions, data_clean_network, data_clean_time, data_clean_profiles, dataset_patterns]
    return all_datas

def drop_critical_nulls(dataset):
    # Columnas críticas
    critic_cols = ['transaction_id', 'account_id', 'timestamp', 'is_fraud']

    existing = [col for col in critic_cols if col in dataset.columns and dataset[col].isnull().sum() > 0]
    dataset = dataset.dropna(subset=existing)

    return dataset

def fix_nulls(dataset):
    # Rellenar con la moda
    flag_cols = ['day_of_week', 'is_weekend', 'mcc_code', 'card_present', 'device_known', 'merchant_country', 'is_foreign_txn', 'has_2fa']
    for col in flag_cols:
        if col in dataset.columns and dataset[col].isnull().sum() > 0:
            dataset[col] = dataset[col].fillna(dataset[col].mode()[0])

    # Hacer la mediana
    median_cols = [
        'amount', 'ip_risk_score', 'time_since_last_s',
        'velocity_1h', 'amount_vs_avg_ratio', 'account_age_days', 'credit_limit'
    ]
    for col in median_cols:
        if col in dataset.columns and dataset[col].isnull().sum() > 0:
            dataset[col] = dataset[col].fillna(dataset[col].median())

    # Rellenar con desconocido
    cat_cols = ['merchant_category', 'device_type']
    for col in cat_cols:
        if col in dataset.columns and dataset[col].isnull().sum() > 0:
            dataset[col] = dataset[col].fillna('Unknown')

    # Rellenar con Legitimate
    if 'fraud_pattern' in dataset.columns and dataset['fraud_pattern'].isnull().sum() > 0:
        dataset['fraud_pattern'] = dataset['fraud_pattern'].fillna('Legitimate').astype('category')
        
    return dataset

def fix_schedule(dataset, timestamp):
    if('hour_of_day' in dataset.columns):
        dataset = dataset.drop('hour_of_day', axis=1)

    if timestamp: dataset['timestamp'] = pd.to_datetime(dataset['timestamp'])
    if dataset['day_of_week'].dtype in ['int64', 'float64', 'object']:
        dataset['day_of_week'] = pd.to_numeric(dataset['day_of_week'], errors='coerce')
        dias_dicc_1_7 = {
            0: "Monday", 1: "Tuesday", 2: "Wednesday", 3: "Thursday", 
            4: "Friday", 5: "Saturday", 6: "Sunday"
        }
        dataset['day_of_week'] = dataset['day_of_week'].map(dias_dicc_1_7).astype('category')

    return dataset

def fix_float_to_int(dataset):
    list_of_targets = ['is_weekend', 'mcc_code', 'card_present', 'device_known', 'is_foreign_txn',
                       'time_since_last_s', 'velocity_1h', 'account_age_days', 'has_2fa', 'is_fraud']
    dataset[list_of_targets] = dataset[list_of_targets].astype('int64')
    return dataset

def processed_strings(dataset):
    df_processed = dataset.copy()
    df_processed['merchant_category'] = df_processed['merchant_category'].str.strip().str.title()

    def format_category(text):
        if pd.isna(text): 
            return text
        
        text = str(text).strip()
        if '_' in text:
            partes = text.split('_')
            # Primera palabra en formato Título, segunda en MAYÚSCULAS entre paréntesis
            return f"{partes[0].title()}({partes[1].lower()})"
        return text.title()
    
    df_processed['device_type'] = df_processed['device_type'].apply(format_category)

    return df_processed

def fix_network_nulls(dataset):
    if 'ring_id' in dataset.columns:
        # Rellenamos los nulos con un texto identificativo y lo hacemos categórico
        dataset['ring_id'] = dataset['ring_id'].fillna('No_Ring').astype('category')
    return dataset

def fix_profiles(dataset):
    dataset['account_type'] = dataset['account_type'].str.strip().str.title()
    return dataset