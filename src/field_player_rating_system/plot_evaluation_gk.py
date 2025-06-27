import os
import mysql.connector
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Crear carpeta de figuras si no existe
os.makedirs("figuras", exist_ok=True)

# Columnas que nos interesan
columns = [
    "basic_performance", "out_of_area_actions", "footwork",
    "reliability", "discipline", "offensive_participation", "rating"
]

# Conexión a la base de datos
def fetch_goalkeeper_data():
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="football_performance_database"
    )
    cursor = conn.cursor()
    query = f"""
        SELECT {', '.join(columns)}
        FROM goalkeeper_ratings
        WHERE rating IS NOT NULL
    """
    cursor.execute(query)
    rows = cursor.fetchall()
    df = pd.DataFrame(rows, columns=columns)
    cursor.close()
    conn.close()
    return df

# Obtener datos
df = fetch_goalkeeper_data()

# Gráfico 1: Boxplot por módulo
plt.figure(figsize=(10, 6))
df_box = df.drop(columns="rating").melt(var_name="Métrica", value_name="Valor")
sns.boxplot(x="Métrica", y="Valor", data=df_box)
plt.title("Distribución de Métricas por Módulo (Boxplot)")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig("figuras/boxplot_metricas.png", dpi=300)
plt.close()

# Gráfico 2: Pairplot de métricas
sns.pairplot(df[columns], corner=True)
plt.suptitle("Pairplot de Métricas de Evaluación", y=1.02)
plt.savefig("figuras/pairplot_metricas.png", dpi=300)
plt.close()

# Gráfico 3: Histograma de ratings
plt.figure(figsize=(8, 5))
sns.histplot(df["rating"], bins=20, kde=True)
plt.title("Distribución de Puntuaciones Finales de Porteros")
plt.xlabel("Rating")
plt.ylabel("Frecuencia")
plt.grid(True)
plt.tight_layout()
plt.savefig("figuras/histograma_ratings.png", dpi=300)
plt.close()

# Gráfico 4: Ranking de correlaciones con la nota final
correlaciones = df.corr(numeric_only=True)["rating"].drop("rating").sort_values(ascending=False)
plt.figure(figsize=(8, 5))
sns.barplot(x=correlaciones.values, y=correlaciones.index)
plt.title("Correlación de Métricas con el Rating Final")
plt.xlabel("Correlación")
plt.ylabel("SubRatings")
plt.tight_layout()
plt.savefig("figuras/correlaciones_barplot.png", dpi=300)
plt.close()
