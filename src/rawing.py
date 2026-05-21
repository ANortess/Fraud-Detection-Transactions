import pandas as pd
import numpy as np
import random

def raw_data(df: pd.DataFrame):
    df_dirty = df.copy()
    rng = np.random.default_rng(seed=42)
    for column in df_dirty.columns:
        random_index = rng.integers(low=5, high=50)
        indices_aleatorios = rng.choice(df_dirty.index, size=random_index, replace=False)
        df_dirty.loc[indices_aleatorios, column] = np.nan
    return df_dirty