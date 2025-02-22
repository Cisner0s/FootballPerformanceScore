from decimal import Decimal

import pandas as pd
from auxiliary_metrics_calculator.database_connection import logger, get_db_cursor
from data_extraction.utils import setup_logger

# Configure logger for team metrics
logger = setup_logger('team_metrics', 'team_metrics.log')


class TeamMetrics:
    """
    Class for calculating team-level auxiliary metrics.
    """

    def fetch_data(self):
        """Fetch required data from the database and pass it to specific calculation functions."""
        logger.info("Fetching data for avg_goals_conceded...")
        data = self.fetch_avg_goals_conceded()
        if data is not None and not data.empty:
            logger.info("Calculating average goals conceded...")
            calculated_data = self.calculate_avg_goals_conceded(data)
            self.store_metrics(calculated_data, "avg_goals_conceded")
        logger.info("Finished processing avg_goals_conceded.")

        logger.info("Fetching data for team_avg_assists...")
        data = self.fetch_team_avg_assists()
        if data is not None and not data.empty:
            logger.info("Calculating team average assists...")
            calculated_data = self.calculate_team_avg_assists(data)
            self.store_metrics(calculated_data, "team_avg_assists")
        logger.info("Finished processing team_avg_assists.")

        logger.info("Fetching data for team_avg_possession...")
        data = self.fetch_team_avg_possession()
        if data is not None and not data.empty:
            logger.info("Calculating team average possession...")
            calculated_data = self.calculate_team_avg_possession(data)
            self.store_metrics(calculated_data, "team_avg_possession")
        logger.info("Finished processing team_avg_possession.")

        logger.info("Fetching data for avg_shots_conceded...")
        data = self.fetch_avg_shots_conceded()
        if data is not None and not data.empty:
            logger.info("Calculating average shots conceded...")
            calculated_data = self.calculate_avg_shots_conceded(data)
            self.store_metrics(calculated_data, "avg_shots_conceded")
        logger.info("Finished processing avg_shots_conceded.")

        logger.info("Fetching data for team_offensive_efficiency...")
        data = self.fetch_team_offensive_efficiency()
        if data is not None and not data.empty:
            logger.info("Calculating team offensive efficiency...")
            calculated_data = self.calculate_team_offensive_efficiency(data)
            self.store_metrics(calculated_data, "team_offensive_efficiency")
        logger.info("Finished processing team_offensive_efficiency.")

        logger.info("Fetching data for team_avg_progressive_passes...")
        data = self.fetch_team_avg_progressive_passes()
        if data is not None and not data.empty:
            logger.info("Calculating team average progressive passes...")
            calculated_data = self.calculate_team_avg_progressive_passes(data)
            self.store_metrics(calculated_data, "team_avg_progressive_passes")
        logger.info("Finished processing team_avg_progressive_passes.")

        logger.info("Fetching data for team_defensive_activity...")
        data = self.fetch_team_defensive_activity()
        if data is not None and not data.empty:
            logger.info("Calculating team defensive activity...")
            calculated_data = self.calculate_team_defensive_activity(data)
            self.store_metrics(calculated_data, "team_defensive_activity")
        logger.info("Finished processing team_defensive_activity.")

        logger.info("Fetching data for team_effective_shot_ratio...")
        data = self.fetch_team_effective_shot_ratio()
        if data is not None and not data.empty:
            logger.info("Calculating team effective shot ratio...")
            calculated_data = self.calculate_team_effective_shot_ratio(data)
            self.store_metrics(calculated_data, "team_effective_shot_ratio")
        logger.info("Finished processing team_effective_shot_ratio.")

        logger.info("Fetching data for possession_efficiency...")
        data = self.fetch_possession_efficiency()
        if data is not None and not data.empty:
            logger.info("Calculating possession efficiency...")
            calculated_data = self.calculate_possession_efficiency(data)
            self.store_metrics(calculated_data, "possession_efficiency")
        logger.info("Finished processing possession_efficiency.")

        logger.info("Fetching data for team_avg_successful_dribbles...")
        data = self.fetch_team_avg_successful_dribbles()
        if data is not None and not data.empty:
            logger.info("Calculating team average successful dribbles...")
            calculated_data = self.calculate_team_avg_successful_dribbles(data)
            self.store_metrics(calculated_data, "team_avg_successful_dribbles")
        logger.info("Finished processing team_avg_successful_dribbles.")

        logger.info("Fetching data for team_difficulty_index...")
        data = self.fetch_team_difficulty_index()
        if data is not None and not data.empty:
            logger.info("Calculating team difficulty index...")
            calculated_data = self.calculate_team_difficulty_index(data)
            self.store_metrics(calculated_data, "team_difficulty_index")
        logger.info("Finished processing team_difficulty_index.")

    def fetch_avg_goals_conceded(self):
        """Retrieve raw data needed to compute avg_goals_conceded."""
        logger.info("Fetching raw data for avg_goals_conceded...")
        query = """
        SELECT t.team_id, t.league_id,
               SUM(CASE WHEN m.home_team_id = t.team_id THEN m.away_score ELSE m.home_score END) AS goals_conceded,
               COUNT(*) AS matches_played
        FROM matches m
        JOIN teams t ON m.home_team_id = t.team_id OR m.away_team_id = t.team_id
        GROUP BY t.team_id, t.league_id
        """

        with get_db_cursor() as (cursor, connection):
            try:
                cursor.execute(query)
                result = cursor.fetchall()  # Lista de diccionarios debido a dictionary=True en get_db_cursor

                if result:
                    data = pd.DataFrame(result, columns=["team_id", "league_id", "goals_conceded", "matches_played"])
                    logger.info(f"Fetched {len(data)} records for avg_goals_conceded.")
                    return data
                else:
                    logger.warning("No data fetched for avg_goals_conceded.")
                    return pd.DataFrame(columns=["team_id", "league_id", "goals_conceded", "matches_played"])

            except Exception as e:
                logger.error(f"Error retrieving avg_goals_conceded data: {e}")
                raise

    from decimal import Decimal  # Importar Decimal para manejo explícito

    def calculate_avg_goals_conceded(self, data):
        """Compute avg_goals_conceded metric and normalize values using fixed range [0, 1]."""
        logger.info("Calculating avg_goals_conceded...")

        # Calcular avg_goals_conceded para cada fila
        data["avg_goals_conceded"] = data.apply(
            lambda row: float(row["goals_conceded"]) / float(row["matches_played"]) if row["matches_played"] > 0 else 0,
            axis=1
        )

        # Calcular mínimos y máximos una sola vez
        min_val = float(data["avg_goals_conceded"].min())
        max_val = float(data["avg_goals_conceded"].max())

        # Encontrar los índices de los equipos con el máximo y mínimo
        max_team_idx = data["avg_goals_conceded"].idxmax()
        min_team_idx = data["avg_goals_conceded"].idxmin()

        # Obtener los team_id correspondientes
        max_team_id = data.loc[max_team_idx, "team_id"]
        min_team_id = data.loc[min_team_idx, "team_id"]

        # Log para mostrar el máximo, mínimo y sus team_id
        logger.info(f"Maximum avg_goals_conceded: {max_val}, Team ID: {max_team_id}")
        logger.info(f"Minimum avg_goals_conceded: {min_val}, Team ID: {min_team_id}")

        # Función de normalización optimizada
        def normalize(avg_goals_conceded, min_val, max_val):
            if max_val > min_val:
                epsilon = 0.1  # Margen para evitar 0 y 1
                normalized_value = (avg_goals_conceded - min_val) / (max_val - min_val)
                adjusted_value = epsilon + (1 - 2 * epsilon) * normalized_value  # Rango [epsilon, 1-epsilon]
                return adjusted_value
            else:
                return 0.5  # Valor neutro si no hay suficientes datos

        # Aplicar la normalización usando los valores precalculados
        data["normalized_avg_goals_conceded"] = data["avg_goals_conceded"].apply(
            lambda x: normalize(x, min_val, max_val)
        )

        logger.info("Finished calculating avg_goals_conceded.")
        return data[["team_id", "league_id", "normalized_avg_goals_conceded"]]

    def fetch_team_avg_assists(self):
        """Retrieve raw data needed to compute team_avg_assists."""
        logger.info("Fetching raw data for team_avg_assists...")
        query = """
        SELECT 
            t.team_id, 
            t.league_id,
            SUM(s.assists) AS total_assists,
            COUNT(DISTINCT m.match_id) AS matches_played
        FROM stats s
        JOIN players p ON s.player_id = p.player_id  -- Unimos con la tabla players
        JOIN teams t ON p.team_id = t.team_id        -- Filtramos por el equipo correcto
        JOIN matches m ON s.match_id = m.match_id
        GROUP BY t.team_id, t.league_id;
        """
        with get_db_cursor() as (cursor, _):
            try:
                cursor.execute(query)
                result = cursor.fetchall()
                if result:
                    data = pd.DataFrame(result, columns=["team_id", "league_id", "total_assists", "matches_played"])
                    logger.info(f"Fetched {len(data)} records for team_avg_assists.")
                    return data
                else:
                    logger.warning("No data fetched for team_avg_assists.")
                    return pd.DataFrame(columns=["team_id", "league_id", "total_assists", "matches_played"])
            except Exception as e:
                logger.error(f"Error retrieving team_avg_assists data: {e}")
                raise

    def calculate_team_avg_assists(self, data):
        """Compute team_avg_assists metric and normalize values using fixed range [0, 1]."""
        logger.info("Calculating team_avg_assists...")

        # Calcular el promedio de asistencias por equipo
        data["team_avg_assists"] = data.apply(
            lambda row: float(row["total_assists"]) / float(row["matches_played"]) if row["matches_played"] > 0 else 0,
            axis=1
        )

        # Logging process
        data.apply(
            lambda row: logger.debug(
                f"Team ID -> {row['team_id']}: {row['total_assists']} / {row['matches_played']} = {float(row['total_assists']) / float(row['matches_played']) if row['matches_played'] > 0 else 0}"
            ),
            axis=1
        )

        # Calcular el mínimo y máximo una sola vez
        min_val = float(data["team_avg_assists"].min())
        max_val = float(data["team_avg_assists"].max())

        # Encontrar los índices de los equipos con el máximo y mínimo
        max_team_idx = data["team_avg_assists"].idxmax()
        min_team_idx = data["team_avg_assists"].idxmin()

        # Obtener los team_id correspondientes
        max_team_id = data.loc[max_team_idx, "team_id"]
        min_team_id = data.loc[min_team_idx, "team_id"]

        # Log para mostrar el máximo, mínimo y sus team_id
        logger.info(f"Maximum team_avg_assists: {max_val}, Team ID: {max_team_id}")
        logger.info(f"Minimum team_avg_assists: {min_val}, Team ID: {min_team_id}")

        # Función de normalización optimizada
        def normalize(avg_assists, min_val, max_val):
            if max_val > min_val:
                epsilon = 0.1  # Margen para evitar 0 y 1
                normalized_value = (avg_assists - min_val) / (max_val - min_val)
                adjusted_value = epsilon + (1 - 2 * epsilon) * normalized_value  # Rango [epsilon, 1-epsilon]
                return adjusted_value
            else:
                return 0.5  # Valor neutro si no hay suficientes datos

        # Aplicar la normalización usando los valores precalculados
        data["normalized_team_avg_assists"] = data["team_avg_assists"].apply(
            lambda x: normalize(x, min_val, max_val)
        )

        logger.info("Finished calculating team_avg_assists.")
        return data[["team_id", "league_id", "normalized_team_avg_assists"]]

    def fetch_team_avg_possession(self):
        """Retrieve raw data needed to compute team_avg_possession, including teams with 0 data."""
        logger.info("Fetching raw data for team_avg_possession...")
        query = """
          WITH match_team_possession AS (
              SELECT p.team_id, m.match_id, 
                     (SUM(sp.touches) * 100.0) / (SELECT SUM(sp2.touches) 
                                                   FROM stats_possession sp2 
                                                   JOIN stats s2 ON sp2.stats_id = s2.stats_id 
                                                   JOIN players p2 ON s2.player_id = p2.player_id 
                                                   WHERE s2.match_id = m.match_id) AS possession_percentage
              FROM stats_possession sp
              JOIN stats s ON sp.stats_id = s.stats_id
              JOIN players p ON s.player_id = p.player_id
              JOIN matches m ON s.match_id = m.match_id
              GROUP BY p.team_id, m.match_id
          )
          SELECT t.team_id, t.league_id,
                 AVG(mt.possession_percentage) AS avg_possession
          FROM teams t
          LEFT JOIN match_team_possession mt ON mt.team_id = t.team_id
          GROUP BY t.team_id, t.league_id
          """
        with get_db_cursor() as (cursor, _):
            try:
                cursor.execute(query)
                result = cursor.fetchall()
                if result:
                    data = pd.DataFrame(result, columns=["team_id", "league_id", "avg_possession"])
                    logger.info(f"Fetched {len(data)} records for team_avg_possession.")
                    return data
                else:
                    logger.warning("No data fetched for team_avg_possession.")
                    return pd.DataFrame(columns=["team_id", "league_id", "avg_possession"])
            except Exception as e:
                logger.error(f"Error retrieving team_avg_possession data: {e}")
                raise


    def calculate_team_avg_possession(self, data):
        """Compute team_avg_possession metric and normalize values using min-max scaling with epsilon."""
        logger.info("Calculating team_avg_possession...")

        teams_with_possession = data.dropna().copy()
        teams_without_possession = data[data.isna().any(axis=1)].copy()

        teams_with_possession["avg_possession"] = teams_with_possession["avg_possession"].apply(
            lambda x: float(x) if isinstance(x, Decimal) else x)

        min_val = float(teams_with_possession["avg_possession"].min())
        max_val = float(teams_with_possession["avg_possession"].max())

        # Encontrar los índices de los equipos con el máximo y mínimo
        max_team_idx = data["avg_possession"].idxmax()
        min_team_idx = data["avg_possession"].idxmin()

        # Obtener los team_id correspondientes
        max_team_id = data.loc[max_team_idx, "team_id"]
        min_team_id = data.loc[min_team_idx, "team_id"]

        # Log para mostrar el máximo, mínimo y sus team_id
        logger.info(f"Maximum avg_possession: {max_val}, Team ID: {max_team_id}")
        logger.info(f"Minimum avg_possession: {min_val}, Team ID: {min_team_id}")

        def normalize(avg_possession, min_val, max_val):
            if max_val > min_val:
                epsilon = 0.1  # Margen para evitar 0 y 1
                normalized_value = (avg_possession - min_val) / (max_val - min_val)
                return epsilon + (1 - 2 * epsilon) * normalized_value
            else:
                return 0.5

        teams_with_possession["normalized_team_avg_possession"] = teams_with_possession["avg_possession"].apply(
            lambda x: normalize(x, min_val, max_val)
        )

        teams_without_possession["avg_possession"] = None
        teams_without_possession["normalized_team_avg_possession"] = None

        teams_without_possession = teams_without_possession.dropna(axis=1, how="all")

        final_data = pd.concat([teams_with_possession, teams_without_possession], ignore_index=True)

        logger.info("Finished calculating team_avg_possession.")
        return final_data[["team_id", "league_id", "avg_possession", "normalized_team_avg_possession"]]

    def fetch_avg_shots_conceded(self):
        """Retrieve raw data needed to compute avg_shots_conceded."""
        logger.info("Fetching raw data for avg_shots_conceded...")
        query = """
            SELECT 
                t.team_id,
                t.league_id,
                CASE 
                    WHEN COUNT(DISTINCT m.match_id) > 0 THEN 
                        SUM(CASE 
                                WHEN m.home_team_id = t.team_id THEN COALESCE(away_team.total_shots, 0)
                                WHEN m.away_team_id = t.team_id THEN COALESCE(home_team.total_shots, 0)
                            END) / COUNT(DISTINCT m.match_id)
                    ELSE 0
                END AS avg_shots_conceded
            FROM 
                matches m
            JOIN 
                teams t ON m.home_team_id = t.team_id OR m.away_team_id = t.team_id
            LEFT JOIN (
                SELECT 
                    m.match_id,
                    t.team_id,
                    SUM(ss.shots) AS total_shots
                FROM 
                    matches m
                JOIN 
                    teams t ON m.home_team_id = t.team_id OR m.away_team_id = t.team_id
                JOIN 
                    stats s ON m.match_id = s.match_id
                JOIN 
                    players p ON s.player_id = p.player_id AND t.team_id = p.team_id
                JOIN 
                    stats_summary ss ON s.stats_id = ss.stats_id
                GROUP BY 
                    m.match_id, t.team_id
            ) home_team ON m.match_id = home_team.match_id AND m.home_team_id = home_team.team_id
            LEFT JOIN (
                SELECT 
                    m.match_id,
                    t.team_id,
                    SUM(ss.shots) AS total_shots
                FROM 
                    matches m
                JOIN 
                    teams t ON m.home_team_id = t.team_id OR m.away_team_id = t.team_id
                JOIN 
                    stats s ON m.match_id = s.match_id
                JOIN 
                    players p ON s.player_id = p.player_id AND t.team_id = p.team_id
                JOIN 
                    stats_summary ss ON s.stats_id = ss.stats_id
                GROUP BY 
                    m.match_id, t.team_id
            ) away_team ON m.match_id = away_team.match_id AND m.away_team_id = away_team.team_id
            GROUP BY 
                t.team_id, t.league_id;
        """
        with get_db_cursor() as (cursor, _):
            try:
                cursor.execute(query)
                result = cursor.fetchall()
                if result:
                    # Asegúrate de que las columnas coincidan con los nombres esperados
                    data = pd.DataFrame(result, columns=["team_id", "league_id", "avg_shots_conceded"])
                    logger.info(f"Fetched {len(data)} records for avg_shots_conceded.")
                    return data
                else:
                    logger.warning("No data fetched for avg_shots_conceded.")
                    return pd.DataFrame(columns=["team_id", "league_id", "avg_shots_conceded"])
            except Exception as e:
                logger.error(f"Error retrieving avg_shots_conceded data: {e}")
                raise

    def calculate_avg_shots_conceded(self, data):
        """Compute avg_shots_conceded metric and normalize values using min-max scaling."""
        logger.info("Calculating avg_shots_conceded...")

        # Reemplazar valores None con 0 de manera segura
        data = data.copy()
        data["avg_shots_conceded"] = data["avg_shots_conceded"].fillna(0)

        # Convertir valores de avg_shots_conceded a float si son Decimal
        data["avg_shots_conceded"] = data["avg_shots_conceded"].apply(float)

        # Filtrar valores mayores que cero para calcular el mínimo y máximo
        filtered_data = data[data["avg_shots_conceded"] > 0]

        if not filtered_data.empty:
            # Calcular mínimos y máximos
            min_val = float(filtered_data["avg_shots_conceded"].min())
            max_val = float(filtered_data["avg_shots_conceded"].max())
        else:
            # Si no hay valores válidos, establecer valores neutros
            min_val = 0.0
            max_val = 1.0
            logger.warning(
                "No valid avg_shots_conceded values greater than zero found. Using default min=0.0, max=1.0.")

        # Logging process
        data.apply(
            lambda row: logger.info(
                f"Team ID -> {row['team_id']}: avg_shots_conceded = {row['avg_shots_conceded']}"
            ),
            axis=1
        )

        # Encontrar los índices de los equipos con el máximo y mínimo
        max_team_idx = data["avg_shots_conceded"].idxmax()
        min_team_idx = data["avg_shots_conceded"].idxmin()

        # Obtener los team_id correspondientes
        max_team_id = data.loc[max_team_idx, "team_id"]
        min_team_id = data.loc[min_team_idx, "team_id"]

        # Log para mostrar el máximo, mínimo y sus team_id
        logger.info(f"Maximum avg_shots_conceded: {max_val}, Team ID: {max_team_id}")
        logger.info(f"Minimum avg_shots_conceded: {min_val}, Team ID: {min_team_id}")

        # Función de normalización min-max
        def normalize(avg_shots_conceded, min_val, max_val):
            if max_val > min_val:
                epsilon = 0.1  # Margen para evitar 0 y 1
                normalized_value = (float(avg_shots_conceded) - min_val) / (max_val - min_val)
                adjusted_value = epsilon + (1 - 2 * epsilon) * normalized_value  # Rango [epsilon, 1-epsilon]
                return adjusted_value
            else:
                return 0.5  # Valor neutro si no hay suficientes datos

        # Aplicar la normalización usando los valores precalculados
        data["normalized_avg_shots_conceded"] = data["avg_shots_conceded"].apply(
            lambda x: normalize(x, min_val, max_val) if x > 0 else None  # Guardar como NULL si es 0
        )

        # Convertir los valores de avg_shots_conceded iguales a 0 a NaN
        data["avg_shots_conceded"] = data["avg_shots_conceded"].apply(lambda x: x if x > 0 else None)

        logger.info("Finished calculating avg_shots_conceded.")
        return data[["team_id", "league_id", "avg_shots_conceded", "normalized_avg_shots_conceded"]]

    def fetch_team_offensive_efficiency(self):
        """Retrieve raw data needed to compute team_offensive_efficiency."""
        logger.info("Fetching raw data for team_offensive_efficiency...")
        query = """
         WITH team_xG AS (
             SELECT p.team_id, s.match_id, SUM(ss.xG) AS total_xG
             FROM stats_summary ss
             JOIN stats s ON ss.stats_id = s.stats_id
             JOIN players p ON s.player_id = p.player_id
             GROUP BY p.team_id, s.match_id
         )
         SELECT t.team_id, t.league_id,
                SUM(CASE WHEN m.home_team_id = t.team_id THEN m.home_score ELSE 0 END +
                    CASE WHEN m.away_team_id = t.team_id THEN m.away_score ELSE 0 END) AS goals_scored,
                COALESCE(SUM(txG.total_xG), 0) AS total_xG,
                COUNT(DISTINCT m.match_id) AS matches_played
         FROM teams t
         JOIN matches m ON m.home_team_id = t.team_id OR m.away_team_id = t.team_id
         LEFT JOIN team_xG txG ON t.team_id = txG.team_id AND m.match_id = txG.match_id
         GROUP BY t.team_id, t.league_id
         """
        with get_db_cursor() as (cursor, _):
            try:
                cursor.execute(query)
                result = cursor.fetchall()
                if result:
                    data = pd.DataFrame(result,
                                        columns=["team_id", "league_id", "goals_scored", "total_xG", "matches_played"])
                    logger.info(f"Fetched {len(data)} records for team_offensive_efficiency.")
                    return data
                else:
                    logger.warning("No data fetched for team_offensive_efficiency.")
                    return pd.DataFrame(columns=["team_id", "league_id", "goals_scored", "total_xG", "matches_played"])
            except Exception as e:
                logger.error(f"Error retrieving team_offensive_efficiency data: {e}")
                raise

    def calculate_team_offensive_efficiency(self, data):
        """Compute team_offensive_efficiency metric and normalize values using min-max scaling with epsilon."""
        logger.info("Calculating team_offensive_efficiency...")

        # Filtrar solo equipos con xG > 0 antes de operar
        teams_with_xg = data[data["total_xG"] > 0].copy()
        teams_without_xg = data[data["total_xG"] == 0].copy()

        teams_with_xg["goals_scored"] = teams_with_xg["goals_scored"].fillna(0).astype(float)
        teams_with_xg["total_xG"] = teams_with_xg["total_xG"].fillna(0).astype(float)
        teams_with_xg["matches_played"] = teams_with_xg["matches_played"].replace(0, 1).astype(float)

        teams_with_xg["team_offensive_efficiency"] = (teams_with_xg["goals_scored"] - teams_with_xg["total_xG"]) / \
                                                     teams_with_xg["matches_played"]

        logger.info("Calculating team offensive efficiency as (goals_scored - total_xG) / matches_played")
        teams_with_xg.apply(
            lambda row: logger.info(
                f"Team ID -> {row['team_id']}: ({row['goals_scored']} - {row['total_xG']}) / {row['matches_played']} = {row['team_offensive_efficiency']}"
            ),
            axis=1
        )

        min_val = float(teams_with_xg["team_offensive_efficiency"].min())
        max_val = float(teams_with_xg["team_offensive_efficiency"].max())

        # Encontrar los índices de los equipos con el máximo y mínimo
        max_team_idx = teams_with_xg["team_offensive_efficiency"].idxmax()
        min_team_idx = teams_with_xg["team_offensive_efficiency"].idxmin()

        # Obtener los team_id correspondientes
        max_team_id = teams_with_xg.loc[max_team_idx, "team_id"]
        min_team_id = teams_with_xg.loc[min_team_idx, "team_id"]

        # Log para mostrar el máximo, mínimo y sus team_id
        logger.info(f"Maximum team_offensive_efficiency: {max_val}, Team ID: {max_team_id}")
        logger.info(f"Minimum team_offensive_efficiency: {min_val}, Team ID: {min_team_id}")

        if min_val < 0:
            teams_with_xg["team_offensive_efficiency"] += abs(min_val)
            max_val += abs(min_val)
            min_val = 0.0

        # Log para mostrar el máximo, mínimo y sus team_id
        logger.info(f"Post absolute value maximum team_offensive_efficiency: {max_val}, Team ID: {max_team_id}")
        logger.info(f"Post absolute value minimum team_offensive_efficiency: {min_val}, Team ID: {min_team_id}")

        def normalize(value, min_val, max_val):
            if max_val > min_val:
                epsilon = 0.1  # Evitar valores extremos de 0 y 1
                normalized_value = (value - min_val) / (max_val - min_val)
                return epsilon + (1 - 2 * epsilon) * normalized_value
            else:
                return 0.5

        teams_with_xg["normalized_team_offensive_efficiency"] = teams_with_xg["team_offensive_efficiency"].apply(
            lambda x: normalize(x, min_val, max_val)
        )

        # Asignar NULL a los equipos con xG = 0
        teams_without_xg["team_offensive_efficiency"] = None
        teams_without_xg["normalized_team_offensive_efficiency"] = None

        # Eliminar columnas completamente nulas de teams_without_xg
        teams_without_xg = teams_without_xg.dropna(axis=1, how="all")

        # Concatenar ambos DataFrames
        final_data = pd.concat([teams_with_xg, teams_without_xg], ignore_index=True)

        logger.info("Finished calculating team_offensive_efficiency.")
        return final_data[["team_id", "league_id", "team_offensive_efficiency", "normalized_team_offensive_efficiency"]]

    def fetch_team_avg_progressive_passes(self):
        """Retrieve raw data needed to compute team_avg_progressive_passes, including teams with 0 passes."""
        logger.info("Fetching raw data for team_avg_progressive_passes...")
        query = """
             WITH team_progressive_passes AS (
                 SELECT p.team_id, s.match_id, SUM(ss.progressive_passes) AS total_progressive_passes
                 FROM stats_summary ss
                 JOIN stats s ON ss.stats_id = s.stats_id
                 JOIN players p ON s.player_id = p.player_id
                 GROUP BY p.team_id, s.match_id
             )
             SELECT t.team_id, t.league_id,
                    COALESCE(SUM(tp.total_progressive_passes), 0) AS total_progressive_passes,
                    COUNT(DISTINCT m.match_id) AS matches_played
             FROM teams t
             LEFT JOIN matches m ON m.home_team_id = t.team_id OR m.away_team_id = t.team_id
             LEFT JOIN team_progressive_passes tp ON t.team_id = tp.team_id AND m.match_id = tp.match_id
             GROUP BY t.team_id, t.league_id
         """
        with get_db_cursor() as (cursor, _):
            try:
                cursor.execute(query)
                result = cursor.fetchall()
                if result:
                    data = pd.DataFrame(result,
                                        columns=["team_id", "league_id", "total_progressive_passes", "matches_played"])
                    logger.info(f"Fetched {len(data)} records for team_avg_progressive_passes.")
                    return data
                else:
                    logger.warning("No data fetched for team_avg_progressive_passes.")
                    return pd.DataFrame(columns=["team_id", "league_id", "total_progressive_passes", "matches_played"])
            except Exception as e:
                logger.error(f"Error retrieving team_avg_progressive_passes data: {e}")
                raise

    def calculate_team_avg_progressive_passes(self, data):
        """Compute team_avg_progressive_passes metric and normalize values using min-max scaling with epsilon."""
        logger.info("Calculating team_avg_progressive_passes...")

        teams_with_passes = data[data["total_progressive_passes"] > 0].copy()
        teams_without_passes = data[data["total_progressive_passes"] == 0].copy()

        teams_with_passes["team_avg_progressive_passes"] = teams_with_passes["total_progressive_passes"].astype(float) / \
                                                           teams_with_passes["matches_played"].astype(float)

        logger.info("Logging progressive passes calculations...")
        teams_with_passes.apply(
            lambda row: logger.info(
                f"Team ID -> {row['team_id']}: {row['total_progressive_passes']} / {row['matches_played']} = {row['team_avg_progressive_passes']}"
            ),
            axis=1
        )

        min_val = float(teams_with_passes["team_avg_progressive_passes"].min())
        max_val = float(teams_with_passes["team_avg_progressive_passes"].max())

        # Encontrar los índices de los equipos con el máximo y mínimo
        max_team_idx = teams_with_passes["team_avg_progressive_passes"].idxmax()
        min_team_idx = teams_with_passes["team_avg_progressive_passes"].idxmin()

        # Obtener los team_id correspondientes
        max_team_id = teams_with_passes.loc[max_team_idx, "team_id"]
        min_team_id = teams_with_passes.loc[min_team_idx, "team_id"]

        # Log para mostrar el máximo, mínimo y sus team_id
        logger.info(f"Maximum team_avg_progressive_passes: {max_val}, Team ID: {max_team_id}")
        logger.info(f"Minimum team_avg_progressive_passes: {min_val}, Team ID: {min_team_id}")

        if min_val < 0:
            teams_with_passes["team_avg_progressive_passes"] += abs(min_val)
            max_val += abs(min_val)
            min_val = 0.0

        # Log para mostrar el máximo, mínimo y sus team_id
        logger.info(f"Post absolute value maximum team_avg_progressive_passes: {max_val}, Team ID: {max_team_id}")
        logger.info(f"Post absolute value minimum team_avg_progressive_passes: {min_val}, Team ID: {min_team_id}")

        def normalize(value, min_val, max_val):
            if max_val > min_val:
                epsilon = 0.1  # Evitar valores extremos de 0 y 1
                normalized_value = (float(value) - min_val) / (max_val - min_val)
                return epsilon + (1 - 2 * epsilon) * normalized_value
            else:
                return 0.5

        teams_with_passes["normalized_team_avg_progressive_passes"] = teams_with_passes[
            "team_avg_progressive_passes"].apply(
            lambda x: normalize(x, min_val, max_val)
        )

        teams_without_passes["team_avg_progressive_passes"] = None
        teams_without_passes["normalized_team_avg_progressive_passes"] = None

        # Eliminar columnas completamente nulas de teams_without_passes
        teams_without_passes = teams_without_passes.dropna(axis=1, how="all")

        final_data = pd.concat([teams_with_passes, teams_without_passes], ignore_index=True)

        logger.info("Finished calculating team_avg_progressive_passes.")
        return final_data[
            ["team_id", "league_id", "team_avg_progressive_passes", "normalized_team_avg_progressive_passes"]]

    def fetch_team_defensive_activity(self):
        """Retrieve raw data needed to compute team_defensive_activity."""
        logger.info("Fetching raw data for team_defensive_activity...")
        query = """
        WITH team_defensive_actions AS (
            SELECT p.team_id, s.match_id, 
                   SUM(sd.tackles + sd.blocks + sd.interceptions + sd.clearances + sd.challenges) AS total_defensive_actions
            FROM stats_defensive_actions sd
            JOIN stats s ON sd.stats_id = s.stats_id
            JOIN players p ON s.player_id = p.player_id
            GROUP BY p.team_id, s.match_id
        )
        SELECT t.team_id, t.league_id,
               COALESCE(SUM(tda.total_defensive_actions), 0) AS total_defensive_actions,
               COUNT(DISTINCT m.match_id) AS matches_played
        FROM teams t
        LEFT JOIN matches m ON m.home_team_id = t.team_id OR m.away_team_id = t.team_id
        LEFT JOIN team_defensive_actions tda ON t.team_id = tda.team_id AND m.match_id = tda.match_id
        GROUP BY t.team_id, t.league_id
        """
        with get_db_cursor() as (cursor, _):
            try:
                cursor.execute(query)
                result = cursor.fetchall()
                if result:
                    data = pd.DataFrame(result,
                                        columns=["team_id", "league_id", "total_defensive_actions", "matches_played"])
                    logger.info(f"Fetched {len(data)} records for team_defensive_activity.")
                    return data
                else:
                    logger.warning("No data fetched for team_defensive_activity.")
                    return pd.DataFrame(columns=["team_id", "league_id", "total_defensive_actions", "matches_played"])
            except Exception as e:
                logger.error(f"Error retrieving team_defensive_activity data: {e}")
                raise

    def calculate_team_defensive_activity(self, data):
        """Compute team_defensive_activity metric and normalize values using min-max scaling with epsilon."""
        logger.info("Calculating team_defensive_activity...")

        teams_with_actions = data[data["total_defensive_actions"] > 0].copy()
        teams_without_actions = data[data["total_defensive_actions"] == 0].copy()

        teams_with_actions["team_defensive_activity"] = teams_with_actions["total_defensive_actions"].astype(float) / \
                                                        teams_with_actions["matches_played"].astype(float)

        logger.info("Logging defensive activity calculations...")
        teams_with_actions.apply(
            lambda row: logger.info(
                f"Team ID -> {row['team_id']}: {row['total_defensive_actions']} / {row['matches_played']} = {row['team_defensive_activity']}"
            ),
            axis=1
        )

        min_val = float(teams_with_actions["team_defensive_activity"].min())
        max_val = float(teams_with_actions["team_defensive_activity"].max())

        # Encontrar los índices de los equipos con el máximo y mínimo
        max_team_idx = teams_with_actions["team_defensive_activity"].idxmax()
        min_team_idx = teams_with_actions["team_defensive_activity"].idxmin()

        # Obtener los team_id correspondientes
        max_team_id = teams_with_actions.loc[max_team_idx, "team_id"]
        min_team_id = teams_with_actions.loc[min_team_idx, "team_id"]

        # Log para mostrar el máximo, mínimo y sus team_id
        logger.info(f"Maximum team_defensive_activity: {max_val}, Team ID: {max_team_id}")
        logger.info(f"Minimum team_defensive_activity: {min_val}, Team ID: {min_team_id}")

        if min_val < 0:
            teams_with_actions["team_defensive_activity"] += abs(min_val)
            max_val += abs(min_val)
            min_val = 0.0

        # Log para mostrar el máximo, mínimo y sus team_id
        logger.info(f"Post absolute value maximum team_defensive_activity: {max_val}, Team ID: {max_team_id}")
        logger.info(f"Post absolute value minimum team_defensive_activity: {min_val}, Team ID: {min_team_id}")

        def normalize(value, min_val, max_val):
            if max_val > min_val:
                epsilon = 0.1  # Evitar valores extremos de 0 y 1
                normalized_value = (float(value) - min_val) / (max_val - min_val)
                return epsilon + (1 - 2 * epsilon) * normalized_value
            else:
                return 0.5

        teams_with_actions["normalized_team_defensive_activity"] = teams_with_actions["team_defensive_activity"].apply(
            lambda x: normalize(x, min_val, max_val)
        )

        teams_without_actions["team_defensive_activity"] = None
        teams_without_actions["normalized_team_defensive_activity"] = None

        # Eliminar columnas completamente nulas de teams_without_passes
        teams_without_actions = teams_without_actions.dropna(axis=1, how="all")

        final_data = pd.concat([teams_with_actions, teams_without_actions], ignore_index=True)

        logger.info("Finished calculating team_defensive_activity.")
        return final_data[["team_id", "league_id", "team_defensive_activity", "normalized_team_defensive_activity"]]

    def fetch_team_effective_shot_ratio(self):
        """Retrieve raw data needed to compute team_effective_shot_ratio."""
        logger.info("Fetching raw data for team_effective_shot_ratio...")
        query = """
        WITH team_shots AS (
            SELECT p.team_id, s.match_id, SUM(ss.shots_on_target) AS total_shots_on_target
            FROM stats_summary ss
            JOIN stats s ON ss.stats_id = s.stats_id
            JOIN players p ON s.player_id = p.player_id
            GROUP BY p.team_id, s.match_id
        )
        SELECT t.team_id, t.league_id,
               SUM(CASE WHEN m.home_team_id = t.team_id THEN m.home_score ELSE 0 END +
                   CASE WHEN m.away_team_id = t.team_id THEN m.away_score ELSE 0 END) AS goals_scored,
               COALESCE(SUM(ts.total_shots_on_target), 0) AS total_shots_on_target,
               COUNT(DISTINCT m.match_id) AS matches_played
        FROM teams t
        LEFT JOIN matches m ON m.home_team_id = t.team_id OR m.away_team_id = t.team_id
        LEFT JOIN team_shots ts ON t.team_id = ts.team_id AND m.match_id = ts.match_id
        GROUP BY t.team_id, t.league_id
        """
        with get_db_cursor() as (cursor, _):
            try:
                cursor.execute(query)
                result = cursor.fetchall()
                if result:
                    data = pd.DataFrame(result, columns=["team_id", "league_id", "goals_scored", "total_shots_on_target", "matches_played"])
                    logger.info(f"Fetched {len(data)} records for team_effective_shot_ratio.")
                    return data
                else:
                    logger.warning("No data fetched for team_effective_shot_ratio.")
                    return pd.DataFrame(columns=["team_id", "league_id", "goals_scored", "total_shots_on_target", "matches_played"])
            except Exception as e:
                logger.error(f"Error retrieving team_effective_shot_ratio data: {e}")
                raise

    def calculate_team_effective_shot_ratio(self, data):
        """Compute team_effective_shot_ratio metric and normalize values using min-max scaling with epsilon."""
        logger.info("Calculating team_effective_shot_ratio...")

        teams_with_shots = data[data["total_shots_on_target"] > 0].copy()
        teams_without_shots = data[data["total_shots_on_target"] == 0].copy()

        teams_with_shots["team_effective_shot_ratio"] = teams_with_shots["goals_scored"].astype(float) / \
                                                        teams_with_shots["total_shots_on_target"].astype(float)

        logger.info("Logging effective shot ratio calculations...")
        teams_with_shots.apply(
            lambda row: logger.info(
                f"Team ID -> {row['team_id']}: {row['goals_scored']} / {row['total_shots_on_target']} = {row['team_effective_shot_ratio']}"
            ),
            axis=1
        )

        min_val = float(teams_with_shots["team_effective_shot_ratio"].min())
        max_val = float(teams_with_shots["team_effective_shot_ratio"].max())

        # Encontrar los índices de los equipos con el máximo y mínimo
        max_team_idx = teams_with_shots["team_effective_shot_ratio"].idxmax()
        min_team_idx = teams_with_shots["team_effective_shot_ratio"].idxmin()

        # Obtener los team_id correspondientes
        max_team_id = teams_with_shots.loc[max_team_idx, "team_id"]
        min_team_id = teams_with_shots.loc[min_team_idx, "team_id"]

        # Log para mostrar el máximo, mínimo y sus team_id
        logger.info(f"Maximum team_effective_shot_ratio: {max_val}, Team ID: {max_team_id}")
        logger.info(f"Minimum team_effective_shot_ratio: {min_val}, Team ID: {min_team_id}")

        if min_val < 0:
            teams_with_shots["team_effective_shot_ratio"] += abs(min_val)
            max_val += abs(min_val)
            min_val = 0.0

        # Log para mostrar el máximo, mínimo y sus team_id
        logger.info(f"Post absolute value maximum team_effective_shot_ratio: {max_val}, Team ID: {max_team_id}")
        logger.info(f"Post absolute value minimum team_effective_shot_ratio: {min_val}, Team ID: {min_team_id}")

        def normalize(value, min_val, max_val):
            if max_val > min_val:
                epsilon = 0.1  # Evitar valores extremos de 0 y 1
                normalized_value = (float(value) - min_val) / (max_val - min_val)
                return epsilon + (1 - 2 * epsilon) * normalized_value
            else:
                return 0.5

        teams_with_shots["normalized_team_effective_shot_ratio"] = teams_with_shots[
            "team_effective_shot_ratio"].apply(
            lambda x: normalize(x, min_val, max_val)
        )

        teams_without_shots["team_effective_shot_ratio"] = None
        teams_without_shots["normalized_team_effective_shot_ratio"] = None

        # Eliminar columnas completamente nulas de teams_without_passes
        teams_without_shots = teams_without_shots.dropna(axis=1, how="all")

        final_data = pd.concat([teams_with_shots, teams_without_shots], ignore_index=True)

        logger.info("Finished calculating team_effective_shot_ratio.")
        return final_data[
            ["team_id", "league_id", "team_effective_shot_ratio", "normalized_team_effective_shot_ratio"]]

    def fetch_possession_efficiency(self):
        """Retrieve raw data needed to compute possession_efficiency."""
        logger.info("Fetching raw data for possession_efficiency...")
        query = """
           SELECT t.team_id, t.league_id,
                  SUM(CASE WHEN m.home_team_id = t.team_id THEN m.home_score ELSE 0 END +
                      CASE WHEN m.away_team_id = t.team_id THEN m.away_score ELSE 0 END) AS goals_scored,
                  tm.metric_value AS team_avg_possession
           FROM teams t
           LEFT JOIN matches m ON m.home_team_id = t.team_id OR m.away_team_id = t.team_id
           LEFT JOIN team_metrics tm ON t.team_id = tm.team_id AND tm.metric_name = 'team_avg_possession'
           GROUP BY t.team_id, t.league_id, tm.metric_value
           """
        with get_db_cursor() as (cursor, _):
            try:
                cursor.execute(query)
                result = cursor.fetchall()
                if result:
                    data = pd.DataFrame(result, columns=["team_id", "league_id", "goals_scored", "team_avg_possession"])
                    logger.info(f"Fetched {len(data)} records for possession_efficiency.")
                    return data
                else:
                    logger.warning("No data fetched for possession_efficiency.")
                    return pd.DataFrame(columns=["team_id", "league_id", "goals_scored", "team_avg_possession"])
            except Exception as e:
                logger.error(f"Error retrieving possession_efficiency data: {e}")
                raise

    def calculate_possession_efficiency(self, data):
        """Compute possession_efficiency metric and normalize values using min-max scaling with epsilon."""
        logger.info("Calculating possession_efficiency...")

        teams_with_possession = data[data["team_avg_possession"].notnull()].copy()
        teams_without_possession = data[data["team_avg_possession"].isnull()].copy()

        # 0.1 extra for reducing how low values affect
        teams_with_possession["possession_efficiency"] = teams_with_possession["goals_scored"].astype(float) / (teams_with_possession["team_avg_possession"].astype(float) + 0.1)

        logger.info("Logging possession efficiency calculations...")
        teams_with_possession.apply(
            lambda row: logger.info(
                f"Team ID -> {row['team_id']}: {row['goals_scored']} / {row['team_avg_possession'] + 0.1} = {row['possession_efficiency']}"
            ),
            axis=1
        )

        min_val = float(teams_with_possession["possession_efficiency"].min())
        max_val = float(teams_with_possession["possession_efficiency"].max())

        # Encontrar los índices de los equipos con el máximo y mínimo
        max_team_idx = teams_with_possession["possession_efficiency"].idxmax()
        min_team_idx = teams_with_possession["possession_efficiency"].idxmin()

        # Obtener los team_id correspondientes
        max_team_id = teams_with_possession.loc[max_team_idx, "team_id"]
        min_team_id = teams_with_possession.loc[min_team_idx, "team_id"]

        # Log para mostrar el máximo, mínimo y sus team_id
        logger.info(f"Maximum possession_efficiency: {max_val}, Team ID: {max_team_id}")
        logger.info(f"Minimum possession_efficiency: {min_val}, Team ID: {min_team_id}")

        if min_val < 0:
            teams_with_possession["possession_efficiency"] += abs(min_val)
            max_val += abs(min_val)
            min_val = 0.0

            # Log para mostrar el máximo, mínimo y sus team_id
        logger.info(f"Post absolute value maximum possession_efficiency: {max_val}, Team ID: {max_team_id}")
        logger.info(f"Post absolute value minimum possession_efficiency: {min_val}, Team ID: {min_team_id}")

        def normalize(value, min_val, max_val):
            if max_val > min_val:
                epsilon = 0.1  # Evitar valores extremos de 0 y 1
                normalized_value = (float(value) - min_val) / (max_val - min_val)
                return epsilon + (1 - 2 * epsilon) * normalized_value
            else:
                return 0.5

        teams_with_possession["normalized_possession_efficiency"] = teams_with_possession["possession_efficiency"].apply(
            lambda x: normalize(x, min_val, max_val)
        )

        teams_without_possession["possession_efficiency"] = None
        teams_without_possession["normalized_possession_efficiency"] = None

        # Eliminar columnas completamente nulas de teams_without_passes
        teams_without_possession = teams_without_possession.dropna(axis=1, how="all")

        final_data = pd.concat([teams_with_possession, teams_without_possession], ignore_index=True)

        logger.info("Finished calculating possession_efficiency.")
        return final_data[["team_id", "league_id", "possession_efficiency", "normalized_possession_efficiency"]]

    def fetch_team_avg_successful_dribbles(self):
        """Retrieve raw data needed to compute team_avg_successful_dribbles."""
        logger.info("Fetching raw data for team_avg_successful_dribbles...")
        query = """
          WITH team_dribbles AS (
              SELECT p.team_id, s.match_id, SUM(sp.take_ons_successful) AS total_successful_dribbles
              FROM stats_possession sp
              JOIN stats s ON sp.stats_id = s.stats_id
              JOIN players p ON s.player_id = p.player_id
              GROUP BY p.team_id, s.match_id
          )
          SELECT t.team_id, t.league_id,
                 COALESCE(SUM(td.total_successful_dribbles), 0) AS total_successful_dribbles,
                 COUNT(DISTINCT m.match_id) AS matches_played
          FROM teams t
          LEFT JOIN matches m ON m.home_team_id = t.team_id OR m.away_team_id = t.team_id
          LEFT JOIN team_dribbles td ON t.team_id = td.team_id AND m.match_id = td.match_id
          GROUP BY t.team_id, t.league_id
          """
        with get_db_cursor() as (cursor, _):
            try:
                cursor.execute(query)
                result = cursor.fetchall()
                if result:
                    data = pd.DataFrame(result,
                                        columns=["team_id", "league_id", "total_successful_dribbles", "matches_played"])
                    logger.info(f"Fetched {len(data)} records for team_avg_successful_dribbles.")
                    return data
                else:
                    logger.warning("No data fetched for team_avg_successful_dribbles.")
                    return pd.DataFrame(columns=["team_id", "league_id", "total_successful_dribbles", "matches_played"])
            except Exception as e:
                logger.error(f"Error retrieving team_avg_successful_dribbles data: {e}")
                raise

    def calculate_team_avg_successful_dribbles(self, data):
        """Compute team_avg_successful_dribbles metric and normalize values using min-max scaling with epsilon."""
        logger.info("Calculating team_avg_successful_dribbles...")

        teams_with_dribbles = data[data["total_successful_dribbles"] > 0].copy()
        teams_without_dribbles = data[data["total_successful_dribbles"] == 0].copy()

        teams_with_dribbles["team_avg_successful_dribbles"] = teams_with_dribbles["total_successful_dribbles"].astype(float) / teams_with_dribbles["matches_played"].astype(float)

        logger.info("Logging successful dribbles calculations...")
        teams_with_dribbles.apply(
            lambda row: logger.info(
                f"Team ID -> {row['team_id']}: {row['total_successful_dribbles']} / {row['matches_played']} = {row['team_avg_successful_dribbles']}"
            ),
            axis=1
        )

        min_val = float(teams_with_dribbles["team_avg_successful_dribbles"].min())
        max_val = float(teams_with_dribbles["team_avg_successful_dribbles"].max())

        # Encontrar los índices de los equipos con el máximo y mínimo
        max_team_idx = teams_with_dribbles["team_avg_successful_dribbles"].idxmax()
        min_team_idx = teams_with_dribbles["team_avg_successful_dribbles"].idxmin()

        # Obtener los team_id correspondientes
        max_team_id = teams_with_dribbles.loc[max_team_idx, "team_id"]
        min_team_id = teams_with_dribbles.loc[min_team_idx, "team_id"]

        # Log para mostrar el máximo, mínimo y sus team_id
        logger.info(f"Maximum team_avg_successful_dribbles: {max_val}, Team ID: {max_team_id}")
        logger.info(f"Minimum team_avg_successful_dribbles: {min_val}, Team ID: {min_team_id}")

        if min_val < 0:
            teams_with_dribbles["possession_efficiency"] += abs(min_val)
            max_val += abs(min_val)
            min_val = 0.0

        logger.info(f"Post absolute value maximum team_avg_successful_dribbles: {max_val}, Team ID: {max_team_id}")
        logger.info(f"Post absolute value minimum team_avg_successful_dribbles: {min_val}, Team ID: {min_team_id}")

        def normalize(value, min_val, max_val):
            if max_val > min_val:
                epsilon = 0.1  # Evitar valores extremos de 0 y 1
                normalized_value = (float(value) - min_val) / (max_val - min_val)
                return epsilon + (1 - 2 * epsilon) * normalized_value
            else:
                return 0.5

        teams_with_dribbles["normalized_team_avg_successful_dribbles"] = teams_with_dribbles["team_avg_successful_dribbles"].apply(
            lambda x: normalize(x, min_val, max_val)
        )

        teams_without_dribbles["team_avg_successful_dribbles"] = None
        teams_without_dribbles["normalized_team_avg_successful_dribbles"] = None

        # Eliminar columnas completamente nulas de teams_without_passes
        teams_without_dribbles = teams_without_dribbles.dropna(axis=1, how="all")

        final_data = pd.concat([teams_with_dribbles, teams_without_dribbles], ignore_index=True)

        logger.info("Finished calculating team_avg_successful_dribbles.")
        return final_data[["team_id", "league_id", "team_avg_successful_dribbles", "normalized_team_avg_successful_dribbles"]]

    def fetch_team_difficulty_index(self):
        """Retrieve raw data needed to compute team_difficulty_index."""
        logger.info("Fetching raw data for team_difficulty_index...")
        query = """
        SELECT t.team_id, t.league_id, 
               tm_off.metric_value AS team_offensive_efficiency,
               tm_def.metric_value AS avg_goals_conceded
        FROM teams t
        LEFT JOIN team_metrics tm_off ON t.team_id = tm_off.team_id AND tm_off.metric_name = 'team_offensive_efficiency'
        LEFT JOIN team_metrics tm_def ON t.team_id = tm_def.team_id AND tm_def.metric_name = 'avg_goals_conceded'
        """
        with get_db_cursor() as (cursor, _):
            try:
                cursor.execute(query)
                result = cursor.fetchall()
                if result:
                    data = pd.DataFrame(result, columns=["team_id", "league_id", "team_offensive_efficiency", "avg_goals_conceded"])
                    logger.info(f"Fetched {len(data)} records for team_difficulty_index.")
                    return data
                else:
                    logger.warning("No data fetched for team_difficulty_index.")
                    return pd.DataFrame(columns=["team_id", "league_id", "team_offensive_efficiency", "avg_goals_conceded"])
            except Exception as e:
                logger.error(f"Error retrieving team_difficulty_index data: {e}")
                raise

    def calculate_team_difficulty_index(self, data):
        """Compute team_difficulty_index metric and normalize values using min-max scaling with epsilon."""
        logger.info("Calculating team_difficulty_index...")

        teams_with_data = data.dropna().copy()
        teams_without_data = data[data.isna().any(axis=1)].copy()

        teams_with_data["team_difficulty_index"] = teams_with_data["team_offensive_efficiency"].astype(float) + (
                    1 - teams_with_data["avg_goals_conceded"].astype(float))

        logger.info("Logging difficulty index calculations...")
        teams_with_data.apply(
            lambda row: logger.info(
                f"Team ID -> {row['team_id']}: {row['team_offensive_efficiency']} + (1 - {row['avg_goals_conceded']}) = {row['team_difficulty_index']}"
            ),
            axis=1
        )

        min_val = float(teams_with_data["team_difficulty_index"].min())
        max_val = float(teams_with_data["team_difficulty_index"].max())

        # Encontrar los índices de los equipos con el máximo y mínimo
        max_team_idx = teams_with_data["team_difficulty_index"].idxmax()
        min_team_idx = teams_with_data["team_difficulty_index"].idxmin()

        # Obtener los team_id correspondientes
        max_team_id = teams_with_data.loc[max_team_idx, "team_id"]
        min_team_id = teams_with_data.loc[min_team_idx, "team_id"]

        # Log para mostrar el máximo, mínimo y sus team_id
        logger.info(f"Maximum team_difficulty_index: {max_val}, Team ID: {max_team_id}")
        logger.info(f"Minimum team_difficulty_index: {min_val}, Team ID: {min_team_id}")

        if min_val < 0:
            teams_with_data["team_difficulty_index"] += abs(min_val)
            max_val += abs(min_val)
            min_val = 0.0

        logger.info(f"Post absolute value maximum team_difficulty_index: {max_val}, Team ID: {max_team_id}")
        logger.info(f"Post absolute value minimum team_difficulty_index: {min_val}, Team ID: {min_team_id}")

        def normalize(value, min_val, max_val):
            if max_val > min_val:
                epsilon = 0.1  # Evitar valores extremos de 0 y 1
                normalized_value = (float(value) - min_val) / (max_val - min_val)
                return epsilon + (1 - 2 * epsilon) * normalized_value
            else:
                return 0.5

        teams_with_data["normalized_team_difficulty_index"] = teams_with_data["team_difficulty_index"].apply(
            lambda x: normalize(x, min_val, max_val)
        )

        teams_without_data["team_difficulty_index"] = None
        teams_without_data["normalized_team_difficulty_index"] = None

        # Eliminar columnas completamente nulas de teams_without_passes
        teams_without_data = teams_without_data.dropna(axis=1, how="all")

        final_data = pd.concat([teams_with_data, teams_without_data], ignore_index=True)

        logger.info("Finished calculating team_difficulty_index.")
        return final_data[["team_id", "league_id", "team_difficulty_index", "normalized_team_difficulty_index"]]

    def store_metrics(self, data, metric_name):
        """Store computed metrics in the database, ensuring updates for existing records."""
        if data.empty:
            logger.warning(f"No data available to store for {metric_name}.")
            return

        logger.info(f"Storing {metric_name} metrics in the database.")

        query = """
        INSERT INTO team_metrics (team_id, league_id, metric_name, metric_value, calculated_at)
        VALUES (%s, %s, %s, %s, NOW())
        ON DUPLICATE KEY UPDATE metric_value = VALUES(metric_value), calculated_at = NOW();
        """

        try:
            with get_db_cursor() as (cursor, connection):
                for _, row in data.iterrows():
                    # Manejar NaN como None para que sea compatible con la base de datos
                    metric_value = None if pd.isna(row.iloc[-1]) else row.iloc[-1]

                    try:
                        logger.info(f"Storing metric: team_id={row['team_id']}, league_id={row['league_id']}, "
                                    f"metric_name={metric_name}, metric_value={metric_value}")

                        cursor.execute(query, (row["team_id"], row["league_id"], metric_name, metric_value))
                    except Exception as e:
                        # Registrar el error específico y continuar con el siguiente registro
                        logger.error(f"Error storing metric for team_id={row['team_id']}: {e}")
                        continue  # Continuar con el siguiente registro

                connection.commit()

            logger.info(f"Successfully stored {metric_name} metrics in the database.")

        except Exception as e:
            logger.error(f"Critical error storing {metric_name} metrics: {e}")
            raise

if __name__ == "__main__":
    logger.info("Starting TeamMetrics execution.")
    try:
        metrics = TeamMetrics()
        metrics.fetch_data()
        logger.info("TeamMetrics execution completed successfully.")
    except Exception as e:
        logger.error(f"Fatal error during execution: {e}")
        raise
