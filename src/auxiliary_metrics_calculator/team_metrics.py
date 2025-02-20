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
        """Retrieve raw data needed to compute team_avg_possession."""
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
        FROM match_team_possession mt
        JOIN teams t ON mt.team_id = t.team_id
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
        """Compute team_avg_possession metric and normalize values using min-max scaling."""
        logger.info("Calculating team_avg_possession...")

        # Convertir avg_possession a float si es decimal.Decimal
        data["avg_possession"] = data["avg_possession"].apply(lambda x: float(x) if isinstance(x, Decimal) else x)

        # Calcular mínimos y máximos una sola vez
        min_val = float(data["avg_possession"].min())
        max_val = float(data["avg_possession"].max())

        # Encontrar los índices de los equipos con el máximo y mínimo
        max_team_idx = data["avg_possession"].idxmax()
        min_team_idx = data["avg_possession"].idxmin()

        # Obtener los team_id correspondientes
        max_team_id = data.loc[max_team_idx, "team_id"]
        min_team_id = data.loc[min_team_idx, "team_id"]

        # Log para mostrar el máximo, mínimo y sus team_id
        logger.info(f"Maximum avg_possession: {max_val}, Team ID: {max_team_id}")
        logger.info(f"Minimum avg_possession: {min_val}, Team ID: {min_team_id}")

        # Función de normalización min-max
        def normalize(avg_possession, min_val, max_val):
            if max_val > min_val:
                epsilon = 0.1  # Margen para evitar 0 y 1
                normalized_value = (avg_possession - min_val) / (max_val - min_val)
                adjusted_value = epsilon + (1 - 2 * epsilon) * normalized_value  # Rango [epsilon, 1-epsilon]
                return adjusted_value
            else:
                return 0.5  # Valor neutro si no hay suficientes datos

        # Aplicar la normalización usando los valores precalculados
        data["normalized_team_avg_possession"] = data["avg_possession"].apply(
            lambda x: normalize(x, min_val, max_val)
        )

        logger.info("Finished calculating team_avg_possession.")
        return data[["team_id", "league_id", "normalized_team_avg_possession"]]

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
