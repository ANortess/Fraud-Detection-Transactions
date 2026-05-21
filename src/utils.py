import numpy as np
import pandas as pd

# Funciones de apoyo o que se repetirian a lo largo de todo el pipeline
def generate_account_spending_profile(df_clean_t, df_clean_ap):
    """Agrupa el gasto de las transacciones, lo cruza con los perfiles de cuenta
    y segmenta a los clientes según sus niveles de gasto (pd.cut).
    Devuelve el DataFrame df_cuentas_saldo corregido.
    """
    # Agrupamos por cuenta y sumamos el total de sus compras
    df_gasto_total = (df_clean_t.groupby('account_id')['amount'].sum().reset_index())
    df_gasto_total.columns = ['account_id', 'total_spent']

    # Realizamos un left-join con account_id
    df_cuentas_saldo = pd.merge(df_clean_ap, df_gasto_total, on='account_id', how='left')
    df_cuentas_saldo['total_spent'] = df_cuentas_saldo['total_spent'].fillna(0)  # Puede que hayan cuentas que no hayan gastado nada, pues lo ponemos a 0

    # Nos metemos con el cut creando las bins y labels
    money_bins = [0, 0.000001, 5000, 10000, 20000, np.inf]  # np.inf es infinito
    spending_labels = [
        'No Spending',
        'Low Spender',
        'Moderate Spender',
        'High Spender',
        'Top Spender',
    ]

    # Aquí aplicamos los labels a los bien en total_spent
    df_cuentas_saldo['spending_profile'] = pd.cut(
        df_cuentas_saldo['total_spent'],
        bins=money_bins,
        labels=spending_labels,
        include_lowest=True,
    )

    return df_cuentas_saldo