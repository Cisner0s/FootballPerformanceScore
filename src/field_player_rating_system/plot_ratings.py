#!/usr/bin/env python3
# ================================================================
#  role_validation_plots.py   (versión sin external_rating)
# ================================================================
import os, argparse, pathlib, warnings, numpy as np, pandas as pd
import mysql.connector, seaborn as sns, matplotlib.pyplot as plt

from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.model_selection import cross_val_predict, KFold
from sklearn.metrics import mean_absolute_error, mean_squared_error

# ---------- 1. Configuración DB ----------
DB = dict(host=os.getenv("DB_HOST", "localhost"),
          user=os.getenv("DB_USER", "root"),
          password=os.getenv("DB_PASSWORD", ""),
          database=os.getenv("DB_NAME", "football_performance_database"))

MODULE_COLS = [
    "defensive_performance",
    "offensive_contribution",
    "playmaking",
    "dribbling_and_carrying",
    "reliability",
    "discipline"
]

# ---------- 2. Carga de datos ----------
def fetch_data(roles: list[str] | None = None) -> pd.DataFrame:
    conn = mysql.connector.connect(**DB)
    sql = f"""
        SELECT fp.{', fp.'.join(MODULE_COLS)},
               fp.rating        AS final_score,
               fp.role_id,
               r.name           AS role_name
        FROM   field_player_ratings fp
        JOIN   roles r  ON fp.role_id = r.role_id
        WHERE  fp.rating IS NOT NULL
          AND  fp.rating BETWEEN 4 AND 10
    """
    params = []
    if roles:
        placeholders = ", ".join(["%s"] * len(roles))
        sql += f" AND (r.name IN ({placeholders}) OR fp.role_id IN ({placeholders}))"
        params.extend(roles)
        params.extend(roles)
    df = pd.read_sql(sql, conn, params=params)
    conn.close()
    return df

# ---------- 3. Utilidades de graficado ----------
def _save(fig, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(path, dpi=300)
    plt.close(fig)

def plot_distribution(df, slug, out):
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.hist(df["final_score"], bins=20, edgecolor="black", color="#2196f3")
    ax.set(title=f"Rating distribution – {slug}", xlabel="Rating", ylabel="#Players")
    _save(fig, out / f"hist_rating_{slug}.png")

def plot_box(df, slug, out):
    fig, ax = plt.subplots(figsize=(10, 6))
    sns.boxplot(data=df[MODULE_COLS], palette="pastel", ax=ax)
    ax.set_xticklabels(ax.get_xticklabels(), rotation=35, ha="right")
    ax.set(title=f"Distribution of Each Sub-module – {slug}", ylabel="Normalised Score")
    _save(fig, out / f"box_modules_{slug}.png")

def plot_corr_matrix(df, slug, out):
    corr = df[MODULE_COLS + ["final_score"]].corr()
    fig, ax = plt.subplots(figsize=(8, 6))
    sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", vmin=-1, vmax=1, ax=ax)
    ax.set(title=f"Correlation Matrix – {slug}")
    _save(fig, out / f"corr_matrix_{slug}.png")

def plot_corr_bar(df, slug, out):
    corrs = df[MODULE_COLS + ["final_score"]].corr()["final_score"].drop("final_score")
    fig, ax = plt.subplots(figsize=(10, 5))
    corrs.sort_values().plot(kind="barh",
                             color=sns.color_palette("viridis", len(corrs)), ax=ax)
    ax.set(title=f"Correlation of Each Module w.r.t Final Score – {slug}",
           xlabel="Pearson r")
    _save(fig, out / f"corr_bar_{slug}.png")

# ---------- 4. Validación estadística ----------
def model_and_crossval(df):
    X = df[MODULE_COLS]
    y = df["final_score"]
    model = make_pipeline(StandardScaler(), Ridge(alpha=1.0))
    cv = KFold(n_splits=5, shuffle=True, random_state=42)
    y_pred = cross_val_predict(model, X, y, cv=cv)
    mae  = mean_absolute_error(y, y_pred)
    rmse = mean_squared_error(y, y_pred)
    return y_pred, mae, rmse

def plot_pred_vs_true(df, y_pred, mae, rmse, slug, out):
    fig, ax = plt.subplots(figsize=(6, 6))
    ax.scatter(df["final_score"], y_pred, alpha=0.2, s=20)
    lims = [4, 10]
    ax.plot(lims, lims, 'r', linewidth=2)
    ax.set(title=f"Cross-validated prediction – {slug}\nMAE={mae:.2f}  RMSE={rmse:.2f}",
           xlabel="True Final Score", ylabel="Predicted")
    ax.set_xlim(lims); ax.set_ylim(lims)
    _save(fig, out / f"scatter_pred_{slug}.png")

def plot_sensitivity(df, slug, out):
    X = df[MODULE_COLS]
    y = df["final_score"]
    pipe = make_pipeline(StandardScaler(), Ridge(alpha=1.0))
    pipe.fit(X, y)
    coefs = pd.Series(pipe.named_steps["ridge"].coef_, index=MODULE_COLS).sort_values()
    fig, ax = plt.subplots(figsize=(10, 5))
    coefs.plot(kind="barh", color="salmon", ax=ax)
    ax.set(title=f"Sensitivity Analysis (β std) – {slug}",
           xlabel="Standardised coefficient")
    _save(fig, out / f"coef_regression_{slug}.png")

# ---------- 5. Orquestador por rol ----------
def run_for_role(df_r, role_name, role_id):
    slug = f"{role_id}_{role_name.replace(' ','_')}".lower()
    out = pathlib.Path("figuras/roles") / slug
    plot_distribution(df_r, slug, out)
    plot_box(df_r, slug, out)
    plot_corr_matrix(df_r, slug, out)
    plot_corr_bar(df_r, slug, out)

    # modelado interno
    y_pred, mae, rmse = model_and_crossval(df_r)
    plot_pred_vs_true(df_r, y_pred, mae, rmse, slug, out)
    plot_sensitivity(df_r, slug, out)

# ---------- 6. Main ----------
def main():
    sns.set(style="whitegrid")
    parser = argparse.ArgumentParser()
    parser.add_argument("--roles", default="all",
                        help="Comma-list of role names/IDs or 'all'")
    args = parser.parse_args()
    roles = None if args.roles.lower() == "all" else args.roles.split(",")

    df = fetch_data(roles)
    if df.empty:
        print("⚠️  No data returned.")
        return

    for role_id, df_r in df.groupby("role_id"):
        role_name = df_r["role_name"].iloc[0]
        print(f"• {role_name:25s} – {len(df_r):7,d} registros")
        run_for_role(df_r, role_name, role_id)

    print("\n✓  Gráficos listos en ./figuras/roles/")

if __name__ == "__main__":
    main()
