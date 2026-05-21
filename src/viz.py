import os
import matplotlib.pyplot as plt
import seaborn as sns

def plot_transactions_by_category(df_ordenado, output_dir="output_dir", name_png="name_png"):
    
    # Tamaño del lienzo 
    plt.figure(figsize=(12, 6))

    colores = sns.color_palette('Set2', 2)
    color_weekday = colores[0]
    color_weekend = colores[1]

    # Inicializar histplot
    ax = sns.histplot(
        data=df_ordenado[df_ordenado['is_weekend'] == 0],
        x='merchant_category',
        color=color_weekday,
        label='Weekday (Mon-Fri)',
        shrink=0.8,
        zorder=1 # Se queda al fondo
    )

    # Ponemos la etiqueta de texto inmediatamente a la primera barra instalada
    ax.bar_label(ax.containers[0], padding=3, fontsize=9, weight='bold')

    # BARRA 2 (Delante): Pintamos Weekend solapada y un poco más estrecha
    sns.histplot(
        data=df_ordenado[df_ordenado['is_weekend'] == 1],
        x='merchant_category',
        color=color_weekend,
        label='Weekend (Sat-Sun)',
        shrink=0.5, # Más delgada para que haga el efecto de solapado visual limpio
        zorder=2,   # Se dibuja por delante
        ax=ax
    )

    # Colocar el precio exacto arriba del cada caja
    ax.bar_label(ax.containers[1], padding=3, fontsize=9, weight='bold')

    # Diseño descriptivo con su texto, fontsize, wigth, pad
    plt.title('Transactions by Merchant Category: Weekdays vs Weekends (Stacked Hist)', fontsize=14, weight='bold', pad=15)
    plt.xlabel('Merchant Category', fontsize=12, labelpad=10)
    plt.ylabel('Number of Transactions', fontsize=12)
    plt.xticks(rotation=45) # Rotación de 54 grados de las etiquetas en el eje X 

    # Diseño de la leyenda
    plt.legend(title='Time of Week')
    
    plt.tight_layout()

    # Crea la carpeta por si no existiese
    os.makedirs(output_dir, exist_ok=True)
    
    # Guardar el png definitivo
    png_path = os.path.join(output_dir, name_png)
    plt.savefig(png_path, dpi=300)
    print(f"[INFO] [HISTPLOT] Gráfico guardado con éxito en: {png_path}")
    plt.close()

def plot_transaction_density_heatmap(df_pivot_tiempo, output_dir="output_dir", name_png="name_png"):
    """Genera y guarda el Heatmap de densidad de transacciones por día y hora."""

    # Tamaño del lienzo
    plt.figure(figsize=(15, 6))

    # Inicializamos el heatmap
    ax = sns.heatmap(
        df_pivot_tiempo, 
        cmap='YlOrRd',
        cbar_kws={'label': 'Number of Transactions'},  # Título del cbar
        annot=True,                                    # Mostrar números en cada cajón
        fmt='.0f'                                      # Muestra los números como enteros
    )

    # Asignamos los números del 0 al 24 para el eje X
    ax.set_xticklabels(range(0, 24), fontsize=11, weight='bold')

    # Recuperamos el cbar y le ponemos un labelpad de 10
    cbar = ax.collections[0].colorbar
    cbar.set_label('Number of Transactions', labelpad=10)

    # Diseño descriptivo con su texto, fontsize, wigth, pad
    plt.title('Heatmap: Transaction Density Throughout the Day and Week', fontsize=14, weight='bold', pad=15)
    plt.xlabel('Hour of the Day (0 - 23)', fontsize=12, labelpad=10)
    plt.ylabel('Day of the Week', fontsize=12, labelpad=10)

    plt.tight_layout()

    # Crea la carpeta por si no existiese
    os.makedirs(output_dir, exist_ok=True)

    # Guardar el png definitivo
    png_path = os.path.join(output_dir, name_png)
    plt.savefig(png_path, dpi=300)
    print(f"[INFO] [HEATMAP] Mapa de calor guardado con éxito en: {png_path}")
    plt.close()

def plot_fraud_by_country(tabla_resumen, output_dir="output_dir", name_png="name_png"):
    """Genera y guarda el gráfico de barras de pérdidas por fraude por país."""

    # Tamaño del lienzo
    plt.figure(figsize=(10, 6))

    # Inicializar el barplot
    ax = sns.barplot(
        data=tabla_resumen,
        x='merchant_country',
        y='Total_Gastado_Fraude',
        color='steelblue',
        edgecolor='black',  # Color del borde de la caja, como una linea
    )

    # Colocar el precio exacto arriba del cada caja
    for container in ax.containers:
        # Prueba a comentar la linea de abajo, lo que pasará es que se pondrán los valores como 4.64536e+06 
        labels = [f'{v.get_height():,.0f} €' for v in container]
        ax.bar_label(container, labels=labels, padding=3, fontsize=10, weight='bold')


    # Diseño descriptivo con su texto, fontsize, wigth, pad
    plt.title(
        'Total Financial Loss by Merchant Country (Only Fraudulent Txns)',
        fontsize=14,
        weight='bold',
        pad=15,
    )
    plt.xlabel('Merchant Country', fontsize=12, labelpad=10)
    plt.ylabel('Total Money Stolen (€)', fontsize=12)

    plt.tight_layout()

    # Crea la carpeta por si no existiese
    os.makedirs(output_dir, exist_ok=True)

    # Guardar el png definitivo
    png_path = os.path.join(output_dir, name_png)
    plt.savefig(png_path, dpi=300)
    print(f"[INFO] [BARPLOT] Gráfico de fraudes guardado con éxito en: {png_path}")
    plt.close()

def plot_spending_share_donut(df_pie_data, output_dir="output_dir", name_png="name_png"):
    """Genera y guarda el gráfico de donut con el reparto de gasto por país."""

    # Tamaño del lienzo
    plt.figure(figsize=(8, 8))
    colors = sns.color_palette('Set2', len(df_pie_data)) # Un degradado azul muy elegante

    # Inicializamos el gráfico circular
    plt.pie(
        df_pie_data['amount'], 
        labels=df_pie_data['merchant_country'], 
        autopct='%1.2f%%',          # Muestra el porcentaje con 1 decimal dentro de la porción
        startangle=90,              # Lo orientamos desde arriba
        colors=colors, 
        textprops={'fontsize': 11, 'weight': 'bold'},
        pctdistance=0.75            # Coloca los porcentajes en una posición limpia
    )

    # Metemos un círculo blanco en medio para hacerlo donut
    centro_circulo = plt.Circle((0, 0), 0.50, fc='white')
    fig = plt.gcf()
    fig.gca().add_artist(centro_circulo)

    # Diseño descriptivo con su texto, fontsize, wigth, pad
    plt.title('Share of Total Money Spent by Merchant Country', fontsize=14, weight='bold', pad=20)

    plt.tight_layout()

    # Crea la carpeta por si no existiese
    os.makedirs(output_dir, exist_ok=True)

    # Guardar el png definitivo
    png_path = os.path.join(output_dir, name_png)
    plt.savefig(png_path, dpi=300)
    print(f"[INFO] [PIE/DONUT] Gráfico de donut guardado con éxito en: {png_path}")
    plt.close()

def plot_spending_by_account_type(df_gasto_por_cuenta, output_dir="output_dir", name_png="name_png"):
    """Genera y guarda el gráfico de barras de gasto total según el tipo de cuenta."""

    # Tamaño del lienzo
    plt.figure(figsize=(9, 5))

    # Inicializamos el barplot
    ax = sns.barplot(
        data=df_gasto_por_cuenta,
        x='account_type',
        y='total_spent',
        hue='account_type',
        palette='Blues_r',  # Degradado de azul (de más oscuro a más claro)
        legend=False        # Añadimos esto para asegurar que no pinte leyendas duplicadas
    )

    # Formateamos los números para que salgan con el símbolo de Euro y separador de miles
    for container in ax.containers:
        labels = [f"€{val:,.0f}" for val in container.datavalues]
        ax.bar_label(container, labels=labels, padding=5, fontsize=11, weight='bold')

    # Diseño descriptivo con su texto, fontsize, wigth, pad
    plt.title('Total Money Spent by Account Type', fontsize=14, weight='bold', pad=15)
    plt.xlabel('Account Type', fontsize=12, labelpad=10)
    plt.ylabel('Total Spent (€)', fontsize=12, labelpad=10)

    # Dejedamos un margen superior en el eje Y para que no se corten las etiquetas de texto
    plt.ylim(0, df_gasto_por_cuenta['total_spent'].max() * 1.15)

    plt.tight_layout()

    # Crea la carpeta por si no existiese
    os.makedirs(output_dir, exist_ok=True)

    # Guardar el png definitivo
    png_path = os.path.join(output_dir, name_png)
    plt.savefig(png_path, dpi=300)
    print(f"[INFO] [BARPLOT] Gráfico de tipo de cuenta guardado con éxito en: {png_path}")
    plt.close()

def plot_customer_distribution_barh(df_resume_ordenado, output_dir="output_dir", name_png="name_png"):
    """Genera y guarda el gráfico de barras horizontales de distribución de
    clientes.
    """

    # Tamaño del lienzo
    plt.figure(figsize=(10, 5))

    # Inicializamos el barplot
    ax = sns.barplot(
        data=df_resume_ordenado,
        x='Percentage (%)',
        y='Spending Profile',
        hue='Spending Profile',
        palette='Blues_d',
        legend=False
    )

    # Pintamos el % exacto al lado de cada barra
    for container in ax.containers:
        ax.bar_label(container, fmt='%.2f%%', padding=8, fontsize=11, weight='bold')

    # Diseño descriptivo con su texto, fontsize, wigth, pad
    plt.title('Customer Base Distribution by Spending Profile',fontsize=14,weight='bold',pad=15,)
    plt.xlabel('Percentage of Total Clients (%)', fontsize=11, labelpad=10)
    plt.ylabel('Spending Profile', fontsize=11)

    # Limitamos el eje X un pelín más allá del máximo para que quepan bien los textos de los %
    plt.xlim(0, df_resume_ordenado['Percentage (%)'].max() * 1.15)

    plt.tight_layout()

    # Crea la carpeta por si no existiese
    os.makedirs(output_dir, exist_ok=True)

    # Guardar el png definitivo
    png_path = os.path.join(output_dir, name_png)
    plt.savefig(png_path, dpi=300)
    print(f"[INFO] [BARPLOT] Gráfico de distribución de clientes guardado en: {png_path}")
    plt.close()

def plot_credit_vs_amount_scatter(df_clean_t, output_dir="output_dir", name_png="name_png"):
    """Genera y guarda el scatterplot de límite de crédito contra el importe de
    la transacción.
    """

    # Tamaño del lienzo
    plt.figure(figsize=(10, 6))

    # Inicializamos el scatterplot básico
    sns.scatterplot(
        data=df_clean_t,
        x='credit_limit',
        y='amount',
        alpha=0.4,  # Alpha de los circulitos
        color='orangered',  # Un color naranja/rojo vivo muy notable
    )

    # Diseño descriptivo con su texto, fontsize, wigth, pad
    plt.title('Credit Limit vs Transaction Amount',fontsize=14,weight='bold',pad=15,)
    plt.xlabel('Credit Limit (€)', fontsize=12, labelpad=10)
    plt.ylabel('Transaction Amount (€)', fontsize=12, labelpad=10)

    plt.tight_layout()

    # Crea la carpeta por si no existiese
    os.makedirs(output_dir, exist_ok=True)

    # Guardar el png definitivo
    png_path = os.path.join(output_dir, name_png)
    plt.savefig(png_path, dpi=300)
    print(f"[INFO] [SCATTERPLOT] Gráfico de dispersión guardado en: {png_path}")
    plt.close()

def plot_fraud_patterns_by_hour(df_fraudes_detallados, output_dir="output_dir", name_png="name_png"):
    """Genera y guarda el countplot de patrones de fraude distribuidos por hora
    del día.
    """

    # Tamaño del lienzo
    plt.figure(figsize=(14, 7))

    # Inicializamos el countplot para contar fraudes por hora, desglosado por tipo
    sns.countplot(
        data=df_fraudes_detallados,
        x='hour',
        hue='fraud_pattern',  # Usamos 'hue' para que pinte cada tipo de fraude de un color diferente
        palette='tab10',  # Una paleta con colores bien diferenciados
    )

    # Diseño descriptivo con su texto, fontsize, wigth, pad (Sin emojis para evitar alertas de fuentes)
    plt.title('Fraud Patterns by Hour of the Day', fontsize=16, pad=15, weight='bold')
    plt.xlabel('Hour of the Day (0 - 23)', fontsize=12, labelpad=10)
    plt.ylabel('Number of Fraudulent Transactions', fontsize=12, labelpad=10)

    # Colocamos las horas en el eje X bien ordenadas del 0 al 23
    plt.xticks(range(0, 24))

    # Colocamos la leyenda fuera del gráfico para que no tape las barras
    plt.legend(title='Fraud Pattern',bbox_to_anchor=(1.02, 1),loc='upper left',fontsize=11,title_fontsize=12)

    plt.tight_layout()

    # Crea la carpeta por si no existiese
    os.makedirs(output_dir, exist_ok=True)

    # Guardar el png definitivo
    png_path = os.path.join(output_dir, name_png)
    plt.savefig(png_path, dpi=300)
    print(f"[INFO] [COUNTPLOT] Gráfico de patrones de fraude por hora guardado en: {png_path}")
    plt.close()

def plot_network_fraud_bubble(df_red_rapida, output_dir="output_dir", name_png="name_png",):
    """Genera y guarda el gráfico de burbujas de detección de fraude en red (Cuenta
    A vs Cuenta B).
    """

    # Tamaño del lienzo
    plt.figure(figsize=(11, 7))

    # Inicializamos el scatterplot / gráfico de burbujas
    ax = sns.scatterplot(
        data=df_red_rapida,
        x='total_spent_a',
        y='total_spent_b',
        hue='same_country',  # Color según si es el mismo país (1) o diferente (0)
        size='spending_diff',  # Tamaño según la diferencia de dinero
        sizes=(20, 400),  # Rango de tamaño de las burbujas
        palette='coolwarm',  # Escala cromática profesional (azul vs rojo)
        alpha=0.75,
        edgecolor='black',
    )

    # Dibujamos la "Línea Espejo" (La diagonal perfecta)
    max_gasto = max(
        df_red_rapida['total_spent_a'].max(),
        df_red_rapida['total_spent_b'].max(),
    )
    plt.plot(
        [0, max_gasto],
        [0, max_gasto],
        color='gray',
        linestyle='--',
        linewidth=1.5,
        label='Perfect Mirror Line (Diff = 0)',
    )

    # Diseño descriptivo con su texto, fontsize, wigth, pad (Sin emojis para evitar alertas)
    plt.title('Network Fraud Detection: Account A vs Account B Behavior',fontsize=15,pad=15,weight='bold',)
    plt.xlabel('Total Spent by Account A (€)', fontsize=12, labelpad=10)
    plt.ylabel('Total Spent by Account B (€)', fontsize=12, labelpad=10)

    # Ajustamos la leyenda para que no estorbe y se entienda
    handles, labels = ax.get_legend_handles_labels()

    # Cambiamos los textos de la leyenda de forma segura
    nuevas_etiquetas = {
        '0': 'Different Country (Suspect)',
        '1': 'Same Country',
        'same_country': 'Country Match',
        'spending_diff': 'Spending Difference (€)',
    }
    labels = [nuevas_etiquetas.get(l, l) for l in labels]
    plt.legend(handles, labels, loc='upper left', bbox_to_anchor=(1.05, 1), title="Network Indicators")

    plt.tight_layout()

    # Crea la carpeta por si no existiese
    os.makedirs(output_dir, exist_ok=True)

    # Guardar el png definitivo
    png_path = os.path.join(output_dir, name_png)
    plt.savefig(png_path, dpi=300)
    print(f"[INFO] [SCATTERPLOT] Gráfico de análisis de red guardado en: {png_path}")
    plt.close()