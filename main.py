# main.py
import os
import shutil
from src import io
from src import rawing
from src import cleaning

from src import features, viz
from src import utils

def main():
    print("🚀 Iniciando el pipeline de datos...")
    
    # Datos originales
    df_original_ap = io.load_data("data/original/account_profiles.zip")
    df_original_fp = io.load_data("data/original/fraud_patterns.zip")
    df_original_ne = io.load_data("data/original/network_edges.zip")
    df_original_tss = io.load_data("data/original/time_series_stats.zip")
    df_original_t = io.load_data("data/original/transactions.zip")

    # Datos a ensuciar
    df_raw_t = rawing.raw_data(df_original_t)
    io.save_data(df_raw_t, "data/raw/transactions_raw.csv")
    
    # Datos a limpiar
    total_data = cleaning.total_cleaning(df_raw_t, df_original_ne, df_original_tss, df_original_ap, df_original_fp)
    os.makedirs("data/clean", exist_ok=True)
    io.save_data(total_data[0], "data/clean/transactions_clean.csv")
    io.save_data(total_data[1], "data/clean/network_edges.csv")
    io.save_data(total_data[2], "data/clean/time_series_stats.csv")
    io.save_data(total_data[3], "data/clean/account_profiles.csv")
    df_patterns = io.load_data("data/original/fraud_patterns.zip")
    io.save_data(df_patterns, "data/clean/fraud_patterns.csv")  
    
    print("\n📊 --- QUEALITY CONTROL REPORT (NULOS) --- 📊")
    print(f'Nulls in accounts profiles: {df_original_ap.isna().sum().sum()} (original) -> {total_data[3].isna().sum().sum()} (clean)')
    print(f'Nulls in network edges:     {df_original_ne.isna().sum().sum()} (original) -> {total_data[1].isna().sum().sum()} (clean)')
    print(f'Nulls in time series stats: {df_original_tss.isna().sum().sum()} (original) -> {total_data[2].isna().sum().sum()} (clean)')
    print(f'Nulls in transactions:      {df_original_t.isna().sum().sum()} (original) -> {df_raw_t.isna().sum().sum()} (raw) -> {total_data[0].isna().sum().sum()} (clean)')
    print("="*50 + "\n")

    print("🚀 INICIANDO ETAPA DE ANÁLISIS Y REPORTES" + "\n")
    print("="*50)
    
    # ---------------------------------------------------------
    # FASE 1: PROCESAMIENTO Y GENERACIÓN DE TABLAS (DATA)
    # ---------------------------------------------------------
    print("\n📦 Fase 1: Extrayendo métricas y generando tablas...")

    # [Tabla 1] Categorías de comercio
    df_ordenado = features.process_transactions_by_category(total_data[0], "src/results/tables", "merchant_category_table.csv", )
    print("  ↳ (1) [OK] merchant_category_table.csv guardada.")

    # [Tabla 2] Densidad horaria (Guarda la tabla pivote y nos devuelve el df_combinado interno si lo adaptamos, o usamos el merge)
    df_pivot_tiempo = features.process_transaction_density(total_data[0], total_data[3], "src/results/tables", "hourly_transaction_density.csv")
    print("  ↳ (2) [OK] hourly_transaction_density.csv guardada.")

    # [Tabla 3 NUEVA] Pérdidas financieras por fraude por país
    tabla_fraudes_pais = features.process_fraud_by_country(total_data[0], "src/results/tables", "fraud_by_country_summary.csv")
    print("  ↳ (3) [OK] fraud_by_country_summary.csv guardada.")

    # [Tabla 4 NUEVA] Cuota de gasto total por país (Donut)
    df_pie_data = features.process_spending_share_by_country(total_data[0], "src/results/tables", "spending_share_by_country.csv")
    print("  ↳ (4) [OK] spending_share_by_country.csv guardada.")

    # [Tabla 5 NUEVA] Distribución de gasto por tipo de cuenta
    df_cuentas_saldo = utils.generate_account_spending_profile(total_data[0], total_data[3])
    df_gasto_cuenta = features.process_spending_by_account_type(df_cuentas_saldo, "src/results/tables", "spending_by_account_type.csv")
    print("  ↳ (5) [OK] spending_by_account_type.csv guardada.")

    # [Tabla 6 NUEVA] Distribución de la base de clientes por perfil de gasto
    df_dist_clientes = features.process_customer_distribution(df_cuentas_saldo, "src/results/tables", "customer_distribution_by_profile.csv")
    print("  ↳ (6) [OK] customer_distribution_by_profile.csv guardada.")

    # [Tabla 7 NUEVA] Límite de crédito vs Importe de transacción
    df_scatter_data = features.process_credit_vs_amount(total_data[0], "src/results/tables", "credit_limit_vs_amount.csv")
    print("  ↳ (7) [OK] credit_limit_vs_amount.csv guardada.")

    # [Tabla 8 NUEVA] Patrones de fraude detallados por hora
    df_fraudes_hora = features.process_fraud_patterns_by_hour(total_data[0], total_data[4], "src/results/tables", "fraud_patterns_by_hour.csv")
    print("  ↳ (8) [OK] fraud_patterns_by_hour.csv guardada.")

    # [Tabla 9 NUEVA] Análisis relacional de redes de fraude (Cuenta A vs B)
    df_red_fraudes = features.process_network_fraud_analysis(total_data[0], total_data[1], "src/results/tables", "network_fraud_analysis.csv")
    print("  ↳ (9) [OK] network_fraud_analysis.csv guardada.")

    # ---------------------------------------------------------
    # FASE 2: GENERACIÓN DE VISUALIZACIONES (GRÁFICOS)
    # ---------------------------------------------------------
    print("\n📊 Fase 2: Renderizando gráficos estadísticos...")

    # [Gráfico 1] Histograma solapado de categorías
    viz.plot_transactions_by_category(df_ordenado, "src/results/viz", "merchant_category_table.png")
    print("  ↳ (1) [OK] merchant_category_table.png generada.")

    # [Gráfico 2] Heatmap de densidad horaria
    viz.plot_transaction_density_heatmap(df_pivot_tiempo, "src/results/viz", "transaction_density_heatmap.png")
    print("  ↳ (2) [OK] transaction_density_heatmap.png generada.")

    # [Gráfico 3 NUEVO] Pérdidas financieras totales por fraude
    viz.plot_fraud_by_country(tabla_fraudes_pais, "src/results/viz", "fraud_by_country_loss.png")
    print("  ↳ (3) [OK] fraud_by_country_loss.png generada.")

    # [Gráfico 4 NUEVO] Donut de cuota de gasto por país
    viz.plot_spending_share_donut(df_pie_data, "src/results/viz", "spending_share_by_country_donut.png")
    print("  ↳ (4) [OK] spending_share_by_country_donut.png generada.")

    # [Gráfico 5 NUEVO] Gráfico de barras de gasto por tipo de cuenta
    viz.plot_spending_by_account_type(df_gasto_cuenta, "src/results/viz", "spending_by_account_type.png")
    print("  ↳ (5) [OK] spending_by_account_type.png generada.")

    # [Gráfico 6 NUEVO] Gráfico de barras horizontales de distribución de clientes
    viz.plot_customer_distribution_barh(df_dist_clientes, "src/results/viz", "customer_distribution_by_profile.png")
    print("  ↳ (6) [OK] customer_distribution_by_profile.png generada.")

    # [Gráfico 7 NUEVO] Scatterplot de límite de crédito vs importe
    viz.plot_credit_vs_amount_scatter(df_scatter_data, "src/results/viz", "credit_limit_vs_amount_scatter.png")
    print("  ↳ (7) [OK] credit_limit_vs_amount_scatter.png generada.")

    # [Gráfico 8 NUEVO] Countplot de patrones de fraude por hora
    viz.plot_fraud_patterns_by_hour(df_fraudes_hora, "src/results/viz", "fraud_patterns_by_hour.png")
    print("  ↳ (8) [OK] fraud_patterns_by_hour.png generada.")

    # [Gráfico 9 NUEVO] Gráfico de burbujas relacional de fraude de red
    viz.plot_network_fraud_bubble(df_red_fraudes, "src/results/viz", "network_fraud_behavior_bubble.png")
    print("  ↳ (9) [OK] network_fraud_behavior_bubble.png generada.")

    print("\n" + "="*50)
    print("✨ ¡Todos los reportes y visualizaciones han sido creados!")
    print("="*50 + "\n")
    
    print(f"✅ ¡Pipeline completado con éxito!")

if __name__ == "__main__":
    main()