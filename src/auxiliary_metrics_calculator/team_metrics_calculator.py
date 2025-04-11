from decimal import Decimal
import pandas as pd
from auxiliary_metrics_calculator.database_connection import logger
from auxiliary_metrics_calculator.utils.log_config import setup_logger

# Configure logger for team metrics calculation
logger = setup_logger('team_metrics_calculator', 'team_metrics_calculator.log')

def normalize(value, min_val, max_val, epsilon=0.1):
    """Normalize a value using min-max scaling with a margin (epsilon)."""
    if value is None or pd.isnull(value):
        return None
    if max_val > min_val:
        normalized_value = (float(value) - min_val) / (max_val - min_val)
        return epsilon + (1 - 2 * epsilon) * normalized_value
    return 0.5


# Dividir datos en dos grupos: con valores válidos (> 0 en columnas específicas) y sin valores válidos (== 0 en columnas específicas)
def split_data_by_columns(data, valid_columns):
    """
    Splits the data into two groups based on the specified columns:
    - `valid_data`: Rows where all specified columns have values > 0.
    - `invalid_data`: Rows where at least one of the specified columns has value == 0.

    Arguments:
        data (pd.DataFrame): The original DataFrame.
        valid_columns (list): List of column names to verify.

    Returns:
        tuple: Two DataFrames, `valid_data` and `invalid_data`.
    """
    # Filtrar filas donde todas las columnas especificadas tienen valores > 0
    valid_data = data[(data[valid_columns] > 0).all(axis=1)].copy()

    # Filtrar filas donde al menos una de las columnas especificadas tiene valor == 0
    invalid_data = data[(data[valid_columns] == 0).any(axis=1)].copy()

    return valid_data, invalid_data

def calculate_metric(data, metric_name, calculation_func, columns, valid_columns=None):
    """
    Generic function to calculate and normalize metrics.
    Args:
        data (pd.DataFrame): Input data.
        metric_name (str): Name of the metric to calculate.
        calculation_func (callable): Function to calculate the raw metric.
        columns (list): Columns to include in the final DataFrame.
        valid_columns (list): Columns to check for validity (values > 0).
    Returns:
        pd.DataFrame: DataFrame with the calculated and normalized metric.
    """
    logger.info(f"Calculating {metric_name}...")

    # Dividir datos en dos grupos: válidos e inválidos
    if valid_columns is None:
        valid_columns = [metric_name]  # Por defecto, usa la columna de la métrica

    valid_data, invalid_data = split_data_by_columns(data, valid_columns)

    # Aplicar la función de cálculo solo a los datos válidos
    try:
        valid_data[metric_name] = valid_data.apply(calculation_func, axis=1)
    except ZeroDivisionError as e:
        logger.error(f"ZeroDivisionError occurred while calculating {metric_name}: {e}")
        raise ValueError(f"Calculation failed due to division by zero in {metric_name}. Check input data.")

    # Manejar valores negativos
    if ((valid_data[metric_name] < 0) & (metric_name != "team_offensive_efficiency")).any():
        logger.warning(f"Negative values found in {metric_name}. Adjusting to absolute values.")
        valid_data[metric_name] += abs(valid_data[metric_name].min())

    # Calcular mínimo y máximo
    min_val = float(valid_data[metric_name].min())
    max_val = float(valid_data[metric_name].max())

    # Encontrar los índices de los equipos con el máximo y mínimo
    max_team_idx = valid_data[metric_name].idxmax()
    min_team_idx = valid_data[metric_name].idxmin()

    # Obtener los team_id correspondientes
    max_team_id = valid_data.loc[max_team_idx, "team_id"]
    min_team_id = valid_data.loc[min_team_idx, "team_id"]

    # Log para mostrar el máximo, mínimo y sus team_id
    logger.info(f"Maximum {metric_name}: {max_val}, Team ID: {max_team_id}")
    logger.info(f"Minimum {metric_name}: {min_val}, Team ID: {min_team_id}")

    # Normalizar los valores
    valid_data[f"normalized_{metric_name}"] = valid_data[metric_name].apply(
        lambda x: normalize(x, min_val, max_val)
    )

    # Manejar datos inválidos
    invalid_data[metric_name] = None
    invalid_data[f"normalized_{metric_name}"] = None
    invalid_data = invalid_data.dropna(axis=1, how="all")

    # Concatenar resultados
    final_data = pd.concat([valid_data, invalid_data], ignore_index=True)
    logger.info(f"Finished calculating {metric_name}.")
    return final_data[columns]

def calculate_avg_goals_conceded(data):
    """Calculate avg_goals_conceded and normalize."""
    def calculation_func(row):
        return float(row["goals_conceded"]) / float(row["matches_played"]) if row["matches_played"] > 0 else 0
    return calculate_metric(
        data=data,
        metric_name="avg_goals_conceded",
        calculation_func=calculation_func,
        columns=["team_id", "league_id", "goals_conceded", "avg_goals_conceded", "normalized_avg_goals_conceded"],
        valid_columns= ["goals_conceded"]
    )

def calculate_team_avg_assists(data):
    """Calculate team_avg_assists and normalize."""
    def calculation_func(row):
        return float(row["total_assists"]) / float(row["matches_played"]) if row["matches_played"] > 0 else 0
    return calculate_metric(
        data=data,
        metric_name="team_avg_assists",
        calculation_func=calculation_func,
        columns=["team_id", "league_id", "total_assists", "team_avg_assists", "normalized_team_avg_assists"],
        valid_columns = ["total_assists"]
    )

def calculate_team_avg_possession(data):
    """Calculate team_avg_possession and normalize."""
    def calculation_func(row):
        return float(row["avg_possession"]) if isinstance(row["avg_possession"], Decimal) else row["avg_possession"]
    return calculate_metric(
        data=data,
        metric_name="avg_possession",
        calculation_func=calculation_func,
        columns=["team_id", "league_id", "avg_possession", "normalized_avg_possession"],
        valid_columns = ["avg_possession"]
    )

def calculate_avg_shots_conceded(data):
    """Calculate avg_shots_conceded and normalize."""
    def calculation_func(row):
        return float(row["avg_shots_conceded"]) if row["avg_shots_conceded"] > 0 else 0
    return calculate_metric(
        data=data,
        metric_name="avg_shots_conceded",
        calculation_func=calculation_func,
        columns=["team_id", "league_id", "avg_shots_conceded", "normalized_avg_shots_conceded"],
        valid_columns = ["avg_shots_conceded"]
    )

def calculate_team_offensive_efficiency(data):
    """Calculate team_offensive_efficiency and normalize."""
    def calculation_func(row):
        return (float(row["goals_scored"]) - float(row["total_xG"])) / float(row["matches_played"])
    return calculate_metric(
        data=data,
        metric_name="team_offensive_efficiency",
        calculation_func=calculation_func,
        columns=["team_id", "league_id",  "goals_scored", "total_xG",
                "team_offensive_efficiency", "normalized_team_offensive_efficiency"],
        valid_columns = ["goals_scored", "total_xG"]
    )

def calculate_team_avg_progressive_passes(data):
    """Calculate team_avg_progressive_passes and normalize."""
    def calculation_func(row):
        return float(row["total_progressive_passes"]) / float(row["matches_played"])
    return calculate_metric(
        data=data,
        metric_name="team_avg_progressive_passes",
        calculation_func=calculation_func,
        columns=["team_id", "league_id", "total_progressive_passes", "team_avg_progressive_passes",
                 "normalized_team_avg_progressive_passes"],
        valid_columns = ["total_progressive_passes"]
    )

def calculate_team_defensive_activity(data):
    """Calculate team_defensive_activity and normalize."""
    def calculation_func(row):
        return float(row["total_defensive_actions"]) / float(row["matches_played"])
    return calculate_metric(
        data=data,
        metric_name="team_defensive_activity",
        calculation_func=calculation_func,
        columns=["team_id", "league_id", "total_defensive_actions",
                "team_defensive_activity", "normalized_team_defensive_activity"],
        valid_columns = ["total_defensive_actions"]
    )

def calculate_team_effective_shot_ratio(data):
    """Calculate team_effective_shot_ratio and normalize."""
    def calculation_func(row):
        return float(row["goals_scored"]) / float(row["total_shots_on_target"])
    return calculate_metric(
        data=data,
        metric_name="team_effective_shot_ratio",
        calculation_func=calculation_func,
        columns=["team_id", "league_id", "total_shots_on_target", "team_effective_shot_ratio", "normalized_team_effective_shot_ratio"],
        valid_columns = ["goals_scored", "total_shots_on_target"]
    )

def calculate_possession_efficiency(data):
    """Calculate possession_efficiency and normalize."""
    def calculation_func(row):
        return float(row["goals_scored"]) / (float(row["team_avg_possession"]*100) + 0.1)
    return calculate_metric(
        data=data,
        metric_name="possession_efficiency",
        calculation_func=calculation_func,
        columns=["team_id", "league_id", "possession_efficiency", "normalized_possession_efficiency"],
        valid_columns = ["goals_scored", "team_avg_possession"]
    )

def calculate_team_avg_successful_dribbles(data):
    """Calculate team_avg_successful_dribbles and normalize."""
    def calculation_func(row):
        return float(row["total_successful_dribbles"]) / float(row["matches_played"])
    return calculate_metric(
        data=data,
        metric_name="team_avg_successful_dribbles",
        calculation_func=calculation_func,
        columns=["team_id", "league_id", "total_successful_dribbles", "team_avg_successful_dribbles", "normalized_team_avg_successful_dribbles"],
        valid_columns = ["total_successful_dribbles"]
    )

def calculate_team_difficulty_index(data):
    """Calculate team_difficulty_index and normalize."""
    def calculation_func(row):
        return float(row["team_offensive_efficiency"]) + (1 - float(row["avg_goals_conceded"]))
    return calculate_metric(
        data=data,
        metric_name="team_difficulty_index",
        calculation_func=calculation_func,
        columns=["team_id", "league_id", "team_difficulty_index", "normalized_team_difficulty_index"],
        valid_columns = ["team_offensive_efficiency", "avg_goals_conceded"]
    )
