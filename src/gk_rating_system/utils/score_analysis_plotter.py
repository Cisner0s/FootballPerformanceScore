import os
import pandas as pd
import matplotlib.pyplot as plt
import mysql.connector
from contextlib import contextmanager

# Ensure plots directory exists
PLOTS_DIR = 'plots'
os.makedirs(PLOTS_DIR, exist_ok=True)

# Database connection
def connect_to_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        database="football_performance_score_database"
    )

@contextmanager
def get_db_cursor():
    conn = connect_to_db()
    cursor = conn.cursor(dictionary=True)
    try:
        yield cursor
    finally:
        cursor.close()
        conn.close()


def fetch_goalkeeper_ratings_df():
    """
    Fetch all rows from goalkeeper_ratings into a DataFrame.
    """
    query = (
        "SELECT player_id, role_id, match_id, rating, basic_performance, "
        "out_of_area_actions, footwork, reliability, discipline, "
        "offensive_participation FROM goalkeeper_ratings"
    )
    with get_db_cursor() as cursor:
        cursor.execute(query)
        rows = cursor.fetchall()
    df = pd.DataFrame(rows)
    # Convert to numeric
    cols = [
        'rating', 'basic_performance', 'out_of_area_actions',
        'footwork', 'reliability', 'discipline', 'offensive_participation'
    ]
    for col in cols:
        df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0.0)
    # normalize rating
    df['normalized_rating'] = (df['rating'] - df['rating'].min()) / (df['rating'].max() - df['rating'].min())
    return df


def plot_correlation_matrix(df):
    """Plot and save correlation matrix between metrics and normalized rating per role."""
    metrics = [
        'basic_performance', 'out_of_area_actions', 'footwork',
        'reliability', 'discipline', 'offensive_participation'
    ]
    # Compute per role
    for role in sorted(df['role_id'].unique()):
        sub = df[df['role_id'] == role]
        corr = sub[metrics + ['normalized_rating']].corr()
        plt.figure(figsize=(8, 6))
        plt.title(f'Correlation Matrix Role {role}')
        plt.imshow(corr, interpolation='none', cmap='coolwarm', vmin=-1, vmax=1)
        plt.colorbar()
        plt.xticks(range(len(corr)), corr.columns, rotation=45)
        plt.yticks(range(len(corr)), corr.columns)
        plt.tight_layout()
        plt.savefig(os.path.join(PLOTS_DIR, f'corr_role{role}.png'))
        plt.close()


def plot_metric_vs_rating(df):
    """Plot and save scatter of each metric vs rating, separate roles."""
    metrics = [
        'basic_performance', 'out_of_area_actions', 'footwork',
        'reliability', 'discipline', 'offensive_participation'
    ]
    for metric in metrics:
        plt.figure()
        for role in sorted(df['role_id'].unique()):
            sub = df[df['role_id'] == role]
            plt.scatter(sub[metric], sub['rating'], alpha=0.6, label=f'Role {role}')
        plt.xlabel(metric)
        plt.ylabel('Rating')
        plt.title(f'{metric} vs Rating')
        plt.legend()
        plt.tight_layout()
        plt.savefig(os.path.join(PLOTS_DIR, f'{metric}_vs_rating.png'))
        plt.close()


def plot_rating_distribution_by_role(df):
    """Plot and save overlay histogram of rating distribution by role."""
    plt.figure()
    for role in sorted(df['role_id'].unique()):
        sub = df[df['role_id'] == role]
        plt.hist(sub['rating'], bins=30, alpha=0.5, label=f'Role {role}')
    plt.title('Rating Distribution by Role')
    plt.xlabel('Rating')
    plt.ylabel('Count')
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(PLOTS_DIR, 'rating_distribution_by_role.png'))
    plt.close()


def main():
    df = fetch_goalkeeper_ratings_df()
    plot_correlation_matrix(df)
    plot_metric_vs_rating(df)
    plot_rating_distribution_by_role(df)
    print(f'Plots saved to {PLOTS_DIR}')

if __name__ == '__main__':
    main()
    main()
