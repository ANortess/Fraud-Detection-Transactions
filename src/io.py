import pandas as pd

def load_data(file_path: str) -> pd.DataFrame:
    """Carga el dataset bruto (soporta .csv y .zip) y valida que no esté vacío."""
    
    # 🚀 Si el archivo de la ruta termina en .zip, Pandas lo abre e inspecciona el CSV de dentro solo
    if file_path.endswith('.zip'):
        df = pd.read_csv(file_path, compression='zip')
    else:
        df = pd.read_csv(file_path)
        
    assert not df.empty, f"Error: El archivo en {file_path} está vacío o no existe."
    return df

def save_data(df: pd.DataFrame, file_path: str):
    """Guarda el dataset procesado (si la ruta acaba en .zip, lo guarda comprimido)."""
    
    # 🚀 Si la ruta que le pasas termina en .zip, Pandas crea el zip directamente ahorrándote espacio
    if file_path.endswith('.zip'):
        df.to_csv(file_path, index=False, compression='zip')
    else:
        df.to_csv(file_path, index=False)
        
    print(f"Archivo guardado exitosamente en: {file_path}")
