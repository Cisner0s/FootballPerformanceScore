import pandas as pd

from data_extraction.utils.log_config import setup_logger

# Configure logger for this module
logger = setup_logger('data_processors', 'data_processors.log')

# Pandas configuration
pd.set_option('display.max_rows', None)
pd.set_option('display.max_columns', None)
pd.set_option('display.width', None)
pd.set_option('display.max_colwidth', None)


def make_unique_columns(columns):
    """Generate unique names for duplicate columns."""
    seen = {}
    new_columns = []
    for col in columns:
        if col not in seen:
            seen[col] = 0
            new_columns.append(col)
        else:
            seen[col] += 1
            new_columns.append(f"{col}.{seen[col]}")
    return new_columns


def parse_value(value, value_type):
    """Convert values to a specific type while handling errors."""
    if pd.isna(value):
        return None
    value = str(value).replace(',', '').strip()
    if value_type == "int" and value.isdigit():
        return int(value)
    if value_type == "float":
        try:
            return float(value)
        except ValueError:
            return None
    return None


def parse_statistics(row, stats_mapping, table_id):
    """
    Parse statistics for a specific row and mapping.

    Args:
        row (pd.Series): The row of data for a player.
        stats_mapping (dict): Mapping of stat names to column names and types.
        table_id (str): ID of the table being processed.

    Returns:
        dict: Parsed statistics as a dictionary.
    """
    parsed_stats = {}
    for stat_name, (column, value_type) in stats_mapping.items():
        try:
            parsed_stats[stat_name] = parse_value(row.get(column, None), value_type)
        except Exception as e:
            logger.error(f"Error parsing {stat_name} ({column}) in table {table_id}: {e}")
            parsed_stats[stat_name] = None
    return parsed_stats


def validate_and_extract_row(df, required_columns, player_name, table_id):
    """
    Validate that required columns exist and extract the row for a specific player.

    Args:
        df (pd.DataFrame): The DataFrame containing player data.
        required_columns (list): List of required column names.
        player_name (str): Name of the player to filter.
        table_id (str): ID of the table being processed.

    Returns:
        pd.Series or None: The row of the player if validation passes, otherwise None.
    """
    # Check for missing columns
    if any(col not in df.columns for col in required_columns):
        logger.warning(f"Missing required columns in table {table_id}: {required_columns}")
        return None

    # Filter the DataFrame for the specific player
    player_row = df.loc[df['Jugador'] == player_name.strip()]
    if player_row.empty:
        logger.warning(f"No data found for player: {player_name} in table {table_id}")
        return None

    # Extract the first matching row
    return player_row.iloc[0]


def process_summary_data(stats, player_name, stats_id):
    """
    Process summary statistics for a specific player and table.

    Args:
        stats (dict): Dictionary containing table IDs as keys and DataFrames as values.
        player_name (str): Name of the player whose data is being processed.
        stats_id (int): Identifier for the statistics entry.

    Returns:
        dict or None: Parsed summary data as a dictionary, or None if no data is found.
    """
    for table_id, df in stats.items():
        if table_id.endswith('_summary'):
            logger.info(f"Processing summary data for table: {table_id}")

            # Ensure columns are uniquely named
            df.columns = make_unique_columns(df.columns)

            # Define required columns for processing
            required_columns = [
                'Jugador', 'Mín', 'Gls.', 'Ass', 'TP', 'TPint', 'Dis', 'DaP', 'TA', 'TR',
                'Toques', 'Tkl', 'Int', 'Bloqueos', 'xG', 'npxG', 'xAG', 'ACT', 'ACG',
                'Cmp', 'Int.', '% Cmp', 'PrgP', 'Transportes', 'PrgC', 'Att', 'Succ'
            ]

            # Validate and extract the player's row
            row = validate_and_extract_row(df, required_columns, player_name, table_id)
            if row is None:
                continue  # Skip to the next iteration if validation fails

            # Define mapping of statistics to column names and types
            stats_mapping = {
                "goals": ('Gls.', "int"),
                "assists": ('Ass', "int"),
                "yellow_cards": ('TA', "int"),
                "red_cards": ('TR', "int"),
                "penalties_scored": ('TP', "int"),
                "penalties_attempted": ('TPint', "int"),
                "shots": ('Dis', "int"),
                "shots_on_target": ('DaP', "int"),
                "touches": ('Toques', "int"),
                "tackles": ('Tkl', "int"),
                "interceptions": ('Int', "int"),
                "blocks": ('Bloqueos', "int"),
                "xG": ('xG', "float"),
                "npxG": ('npxG', "float"),
                "xAG": ('xAG', "float"),
                "shot_creating_actions": ('ACT', "int"),
                "goal_creating_actions": ('ACG', "int"),
                "passes_completed": ('Cmp', "int"),
                "passes_attempted": ('Int.', "int"),
                "pass_completion_rate": ('% Cmp', "float"),
                "progressive_passes": ('PrgP', "int"),
                "carries": ('Transportes', "int"),
                "progressive_carries": ('PrgC', "int"),
                "take_ons_attempted": ('Att', "int"),
                "take_ons_successful": ('Succ', "int")
            }

            # Parse the statistics
            parsed_stats = parse_statistics(row, stats_mapping, table_id)

            summary_data = {"stats_id": stats_id}
            summary_data.update(parsed_stats)

            logger.info(f"Processed summary data for player {player_name} in table {table_id}")
            return summary_data

    return None


def process_passing_data(stats, player_name, stats_id):
    """
    Process passing statistics for a specific player and table.

    Args:
        stats (dict): Dictionary containing table IDs as keys and DataFrames as values.
        player_name (str): Name of the player whose data is being processed.
        stats_id (int): Identifier for the statistics entry.

    Returns:
        dict or None: Parsed passing data as a dictionary, or None if no data is found.
    """
    for table_id, df in stats.items():
        if table_id.endswith('_passing'):
            logger.info(f"Processing passing data for table: {table_id}")

            # Ensure columns are uniquely named
            df.columns = make_unique_columns(df.columns)

            # Define required columns for processing
            required_columns = [
                'Jugador', 'Cmp', 'Int.', '% Cmp', 'Dist. tot.', 'Dist. prg.', 'Ass', 'xAG', 'xA', 'PC',
                '1/3', 'PPA', 'CrAP', 'PrgP', 'Cmp.1', 'Int..1', '% Cmp.1', 'Cmp.2', 'Int..2', '% Cmp.2',
                'Cmp.3', 'Int..3', '% Cmp.3'
            ]

            missing_columns = [col for col in required_columns if col not in df.columns]
            if missing_columns:
                logger.error(f"Missing columns in {table_id}: {missing_columns}")
                continue

            # Validate and extract the player's row
            row = validate_and_extract_row(df, required_columns, player_name, table_id)
            if row is None:
                continue  # Skip to the next iteration if validation fails

            # Define the columns to parse dynamically
            stats_mapping = {
                "passes_completed": ('Cmp', "int"),
                "passes_attempted": ('Int.', "int"),
                "pass_completion_pct": ('% Cmp', "float"),
                "passes_total_distance": ('Dist. tot.', "int"),
                "passes_progressive_distance": ('Dist. prg.', "int"),
                "assists": ('Ass', "int"),
                "expected_assisted_goals": ('xAG', "float"),
                "expected_assists": ('xA', "float"),
                "key_passes": ('PC', "int"),
                "passes_into_final_third": ('1/3', "int"),
                "passes_into_penalty_area": ('PPA', "int"),
                "crosses_into_penalty_area": ('CrAP', "int"),
                "progressive_passes": ('PrgP', "int"),
                "passes_completed_short": ('Cmp.1', "int"),
                "passes_attempted_short": ('Int..1', "int"),
                "pass_completion_pct_short": ('% Cmp.1', "float"),
                "passes_completed_medium": ('Cmp.2', "int"),
                "passes_attempted_medium": ('Int..2', "int"),
                "pass_completion_pct_medium": ('% Cmp.2', "float"),
                "passes_completed_long": ('Cmp.3', "int"),
                "passes_attempted_long": ('Int..3', "int"),
                "pass_completion_pct_long": ('% Cmp.3', "float"),
            }

            # Parse the statistics
            parsed_stats = parse_statistics(row, stats_mapping, table_id)

            # Create a dictionary for the passing data
            passing_data = {"stats_id": stats_id}
            passing_data.update(parsed_stats)

            logger.info(f"Processed passing data for player {player_name} in table {table_id}")
            return passing_data

    return None


def process_passing_types_data(stats, player_name, stats_id):
    """
    Process passing types statistics for a specific player and table.

    Args:
        stats (dict): Dictionary containing table IDs as keys and DataFrames as values.
        player_name (str): Name of the player whose data is being processed.
        stats_id (int): Identifier for the statistics entry.

    Returns:
        dict or None: Parsed passing types data as a dictionary, or None if no data is found.
    """
    for table_id, df in stats.items():
        if table_id.endswith('_passing_types'):
            logger.info(f"Processing passing types data for table: {table_id}")

            # Ensure columns are uniquely named
            df.columns = make_unique_columns(df.columns)

            # Define required columns for processing
            required_columns = [
                'Jugador', 'Int.', 'Balón vivo', 'Balón muerto', 'FK', 'PL', 'Camb.', 'Pcz', 'Lanz.', 'SE',
                'Dentro', 'Fuera', 'Rect.', 'Cmp', 'PA', 'Bloqueos'
            ]

            # Validate and extract the player's row
            row = validate_and_extract_row(df, required_columns, player_name, table_id)
            if row is None:
                continue  # Skip to the next iteration if validation fails

            # Define the columns to parse dynamically
            stats_mapping = {
                "passes_live": ('Balón vivo', "int"),
                "passes_dead": ('Balón muerto', "int"),
                "passes_free_kicks": ('FK', "int"),
                "through_balls": ('PL', "int"),
                "passes_switches": ('Camb.', "int"),
                "crosses": ('Pcz', "int"),
                "throw_ins": ('Lanz.', "int"),
                "corner_kicks": ('SE', "int"),
                "corner_kicks_in": ('Dentro', "int"),
                "corner_kicks_out": ('Fuera', "int"),
                "corner_kicks_straight": ('Rect.', "int"),
                "passes_completed": ('Cmp', "int"),
                "passes_offside": ('PA', "int"),
                "passes_blocked": ('Bloqueos', "int")
            }

            # Parse the statistics
            parsed_stats = parse_statistics(row, stats_mapping, table_id)

            # Create a dictionary for the passing types data
            passing_types_data = {"stats_id": stats_id}
            passing_types_data.update(parsed_stats)

            logger.info(f"Processed passing types data for player {player_name} in table {table_id}")
            return passing_types_data

    return None


def process_defensive_actions_data(stats, player_name, stats_id):
    """
    Process defensive actions statistics for a specific player and table.

    Args:
        stats (dict): Dictionary containing table IDs as keys and DataFrames as values.
        player_name (str): Name of the player whose data is being processed.
        stats_id (int): Identifier for the statistics entry.

    Returns:
        dict or None: Parsed defensive actions data as a dictionary, or None if no data is found.
    """
    for table_id, df in stats.items():
        if table_id.endswith('_defense'):
            logger.info(f"Processing defensive actions data for table: {table_id}")

            # Ensure columns are uniquely named
            df.columns = make_unique_columns(df.columns)

            # Check for required columns
            required_columns = [
                'Jugador', 'Tkl', 'Att', 'TklG', '3.º def.', '3.º cent.', '3.º ataq.', 'Tkl%',
                'Pérdida', 'Bloqueos', 'Dis', 'Pases', 'Int', 'Tkl+Int', 'Desp.', 'Err'
            ]

            # Validate and extract the player's row
            row = validate_and_extract_row(df, required_columns, player_name, table_id)
            if row is None:
                continue  # Skip to the next iteration if validation fails

            # Define the columns to parse dynamically
            stats_mapping = {
                "tackles": ('Tkl', "int"),
                "tackles_won": ('TklG', "int"),
                "tackles_def_3rd": ('3.º def.', "int"),
                "tackles_mid_3rd": ('3.º cent.', "int"),
                "tackles_att_3rd": ('3.º ataq.', "int"),
                "challenge_won": ('Tkl', "int"),
                "challenges": ('Att', "int"),
                "challenge_tackles_pct": ('Tkl%', "float"),
                "challenges_lost": ('Pérdida', "int"),
                "blocks": ('Bloqueos', "int"),
                "blocked_shots": ('Dis', "int"),
                "blocked_passes": ('Pases', "int"),
                "interceptions": ('Int', "int"),
                "tackles_interceptions": ('Tkl+Int', "int"),
                "clearances": ('Desp.', "int"),
                "errors": ('Err', "int")
            }

            # Parse the statistics
            parsed_stats = parse_statistics(row, stats_mapping, table_id)

            # Create a dictionary for the defensive actions data
            defensive_data = {"stats_id": stats_id}
            defensive_data.update(parsed_stats)

            logger.info(f"Processed defensive actions data for player {player_name} in table {table_id}")
            return defensive_data

    return None


def process_possession_data(stats, player_name, stats_id):
    """
    Process possession statistics for a specific player and table.

    Args:
        stats (dict): Dictionary containing table IDs as keys and DataFrames as values.
        player_name (str): Name of the player whose data is being processed.
        stats_id (int): Identifier for the statistics entry.

    Returns:
        dict or None: Parsed possession data as a dictionary, or None if no data is found.
    """
    for table_id, df in stats.items():
        if table_id.endswith('_possession'):
            logger.info(f"Processing possession data for table: {table_id}")

            # Ensure columns are uniquely named
            df.columns = make_unique_columns(df.columns)

            # Define required columns for processing
            required_columns = [
                'Jugador', 'Toques', 'Def. pen.', '3.º def.', '3.º cent.', '3.º ataq.', 'Ataq. pen.',
                'Balón vivo', 'Att', 'Succ', 'Exitosa%', 'Tkld', 'Tkld%', 'Transportes', 'Dist. tot.',
                'Dist. prg.', 'PrgC', '1/3', 'TAP', 'Errores de control', 'Des', 'Rec', 'PrgR'
            ]

            # Validate and extract the player's row
            row = validate_and_extract_row(df, required_columns, player_name, table_id)
            if row is None:
                continue  # Skip to the next iteration if validation fails

            # Define mapping of statistics to column names and types
            stats_mapping = {
                "touches": ('Toques', "int"),
                "touches_def_pen_area": ('Def. pen.', "int"),
                "touches_def_3rd": ('3.º def.', "int"),
                "touches_mid_3rd": ('3.º cent.', "int"),
                "touches_att_3rd": ('3.º ataq.', "int"),
                "touches_att_pen_area": ('Ataq. pen.', "int"),
                "touches_live_ball": ('Balón vivo', "int"),
                "take_ons_attempted": ('Att', "int"),
                "take_ons_successful": ('Succ', "int"),
                "take_ons_successful_pct": ('Exitosa%', "float"),
                "take_ons_tackled": ('Tkld', "int"),
                "take_ons_tackled_pct": ('Tkld%', "float"),
                "carries": ('Transportes', "int"),
                "carries_distance": ('Dist. tot.', "int"),
                "carries_progressive_distance": ('Dist. prg.', "int"),
                "progressive_carries": ('PrgC', "int"),
                "carries_into_final_third": ('1/3', "int"),
                "carries_into_penalty_area": ('TAP', "int"),
                "miscontrols": ('Errores de control', "int"),
                "dispossessed": ('Des', "int"),
                "passes_received": ('Rec', "int"),
                "progressive_passes_received": ('PrgR', "int")
            }

            # Parse the statistics
            parsed_stats = parse_statistics(row, stats_mapping, table_id)

            # Create a dictionary for the possession data
            possession_data = {"stats_id": stats_id}
            possession_data.update(parsed_stats)

            logger.info(f"Processed possession data for player {player_name} in table {table_id}")
            return possession_data

    return None


def process_miscellaneous_data(stats, player_name, stats_id):
    """
    Process miscellaneous statistics for a specific player and table.

    Args:
        stats (dict): Dictionary containing table IDs as keys and DataFrames as values.
        player_name (str): Name of the player whose data is being processed.
        stats_id (int): Identifier for the statistics entry.

    Returns:
        dict or None: Parsed miscellaneous data as a dictionary, or None if no data is found.
    """
    for table_id, df in stats.items():
        if table_id.endswith('_misc'):
            logger.info(f"Processing miscellaneous data for table: {table_id}")

            # Ensure columns are uniquely named
            df.columns = make_unique_columns(df.columns)

            # Define required columns for processing
            required_columns = [
                'Jugador', 'TA', 'TR', '2a amarilla', 'Fls', 'FR', 'PA', 'Pcz', 'Int', 'TklG',
                'Penal ejecutado', 'Penal concedido', 'GC', 'Recup.', 'Ganados', 'Perdidos', '% de ganados'
            ]

            # Validate and extract the player's row
            row = validate_and_extract_row(df, required_columns, player_name, table_id)
            if row is None:
                continue  # Skip to the next iteration if validation fails

            stats_mapping = {
                "cards_yellow": ('TA', "int"),
                "cards_red": ('TR', "int"),
                "cards_yellow_red": ('2a amarilla', "int"),
                "fouls_committed": ('Fls', "int"),
                "fouls_drawn": ('FR', "int"),
                "offsides": ('PA', "int"),
                "crosses": ('Pcz', "int"),
                "interceptions": ('Int', "int"),
                "tackles_won": ('TklG', "int"),
                "penalty_kicks_won": ('Penal ejecutado', "int"),
                "penalty_kicks_conceded": ('Penal concedido', "int"),
                "own_goals": ('GC', "int"),
                "ball_recoveries": ('Recup.', "int"),
                "aerials_won": ('Ganados', "int"),
                "aerials_lost": ('Perdidos', "int"),
                "aerials_won_pct": ('% de ganados', "float")
            }

            # Parse the statistics
            parsed_stats = parse_statistics(row, stats_mapping, table_id)

            # Create a dictionary for the miscellaneous data
            miscellaneous_data = {"stats_id": stats_id}
            miscellaneous_data.update(parsed_stats)

            logger.info(f"Processed miscellaneous data for player {player_name} in table {table_id}")
            return miscellaneous_data

    return None


def process_goalkeeper_stats(stats, player_name, match_id, player_id):
    """
    Process goalkeeper statistics for a specific player and table.

    Args:
        stats (dict): Dictionary containing table IDs as keys and DataFrames as values.
        player_name (str): Name of the player whose data is being processed.
        match_id (int): Identifier for the match.
        player_id (int): Identifier for the player.

    Returns:
        dict or None: Parsed goalkeeper data as a dictionary, or None if no data is found.
    """
    for table_id, df in stats.items():
        if table_id.startswith('keeper_stats_'):
            logger.info(f"Processing goalkeeper stats for table: {table_id}")

            # Ensure columns are uniquely named
            df.columns = make_unique_columns(df.columns)

            # Define required columns for processing
            required_columns = [
                'Jugador', 'Mín', 'DaPC', 'GC', 'Salvadas', '% Salvadas', 'PSxG', 'Cmp', 'Int.',
                '% Cmp', 'Att (GK)', 'TI', '%deLanzamientos', 'Long. prom.', 'Int.', '%deLanzamientos',
                'Long. prom.', 'Opp', 'Stp', '% de Stp', 'Núm. de OPA', 'DistProm.'
            ]

            # Validate and extract the player's row
            row = validate_and_extract_row(df, required_columns, player_name, table_id)
            if row is None:
                continue  # Skip to the next iteration if validation fails

            # Define mapping of statistics to column names and types
            stats_mapping = {
                "minutes_played": ('Mín', "int"),
                "gk_shots_on_target_against": ('DaPC', "int"),
                "gk_goals_against": ('GC', "int"),
                "gk_saves": ('Salvadas', "int"),
                "gk_save_pct": ('% Salvadas', "float"),
                "gk_psxg": ('PSxG', "float"),
                "gk_passes_completed_launched": ('Cmp', "int"),
                "gk_passes_launched": ('Int.', "int"),
                "gk_passes_pct_launched": ('% Cmp', "float"),
                "gk_passes": ('Att (GK)', "int"),
                "gk_passes_throws": ('TI', "int"),
                "gk_pct_passes_launched": ('%deLanzamientos', "float"),
                "gk_passes_length_avg": ('Long. prom.', "float"),
                "gk_goal_kicks": ('Int.', "int"),
                "gk_pct_goal_kicks_launched": ('%deLanzamientos', "float"),
                "gk_goal_kick_length_avg": ('Long. prom.', "float"),
                "gk_crosses": ('Opp', "int"),
                "gk_crosses_stopped": ('Stp', "float"),
                "gk_crosses_stopped_pct": ('% de Stp', "float"),
                "gk_def_actions_outside_pen_area": ('Núm. de OPA', "int"),
                "gk_avg_distance_def_actions": ('DistProm.', "float")
            }

            # Parse the statistics
            parsed_stats = parse_statistics(row, stats_mapping, table_id)

            # Create a dictionary for the goalkeeper stats
            goalkeeper_data = {
                "player_id": player_id,
                "match_id": match_id
            }
            goalkeeper_data.update(parsed_stats)

            logger.info(f"Processed goalkeeper stats for player {player_name} in table {table_id}")
            return goalkeeper_data

    return None
