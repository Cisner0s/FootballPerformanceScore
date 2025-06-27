from sqlalchemy import create_engine
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
import matplotlib.pyplot as plt
import seaborn as sns
import os

# Configuración inicial de la conexión a base de datos (ajustar si es necesario)
DB_USER = "root"
DB_PASSWORD = ""
DB_HOST = "localhost"
DB_PORT = "3306"
DB_NAME = "football_performance_database"

DATABASE_URL = f"mysql+mysqlconnector://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
engine = create_engine(DATABASE_URL)

# ─── CARGAR DATOS ────────────────────────────────────────────────────────────
df_metrics = pd.read_sql("SELECT team_id, metric_name, metric_value FROM team_metrics", engine)
df_pivot = df_metrics.pivot_table(index='team_id', columns='metric_name', values='metric_value')
df_filled = df_pivot.fillna(df_pivot.mean())

# ─── PCA ─────────────────────────────────────────────────────────────────────
scaler = StandardScaler()
scaled = scaler.fit_transform(df_filled)

pca = PCA(n_components=3)
pca.fit(scaled)

loadings = pd.DataFrame(pca.components_, columns=df_filled.columns, index=["PC1", "PC2", "PC3"])

# ─── MOSTRAR CARGAS Y VISUALIZAR ─────────────────────────────────────────────
for pc in ["PC1", "PC2", "PC3"]:
    print(f"\n🔹 {pc} — Principales métricas influyentes")

    top_pos = loadings.loc[pc].sort_values(ascending=False).head(5)
    top_neg = loadings.loc[pc].sort_values().head(5)

    print("  + Más influyentes (+):")
    for feature, val in top_pos.items():
        print(f"    {feature:<30} {val:.3f}")

    print("  - Más influyentes (-):")
    for feature, val in top_neg.items():
        print(f"    {feature:<30} {val:.3f}")

    # ─ Visualización de barras ─
    fig, ax = plt.subplots(figsize=(10, 6))
    features = list(top_pos.index) + list(top_neg.index)
    values = list(top_pos.values) + list(top_neg.values)
    colors = ["green"] * 5 + ["red"] * 5

    ax.barh(features, values, color=colors)
    ax.set_title(f"{pc} — Métricas más influyentes", fontsize=14)
    ax.set_xlabel("Peso en el componente")
    ax.grid(True)
    plt.tight_layout()
    plt.gca().invert_yaxis()
    plt.show()

# ─── GUARDAR COMO CSV ────────────────────────────────────────────────────────
loadings.T.to_csv("pca_component_weights.csv")
print("\n✅ Pesos de los componentes guardados en pca_component_weights.csv")