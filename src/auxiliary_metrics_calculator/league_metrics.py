import pandas as pd

from auxiliary_metrics_calculator.database_connection import logger
from auxiliary_metrics_calculator.utils.log_config import setup_logger

# Configure logger for league metrics
logger = setup_logger('league_metrics', 'league_metrics.log')


class LeagueMetrics():
    """
    Class for calculating league-level auxiliary metrics.
    """

    def fetch_data(self):
        """
        Fetch total defensive actions recorded in league matches.
        """
        logger.info("Fetching league defensive actions from the database.")
        query = """
        SELECT l.league_id, 
               SUM(sd.tackles + sd.blocks + sd.interceptions + sd.clearances) AS total_def_actions,
               COUNT(DISTINCT m.match_id) AS total_matches
        FROM stats_defensive_actions sd
        JOIN stats s ON sd.stats_id = s.stats_id
        JOIN matches m ON s.match_id = m.match_id
        JOIN teams t ON m.home_team_id = t.team_id OR m.away_team_id = t.team_id
        JOIN leagues l ON t.league_id = l.league_id
        GROUP BY l.league_id;
        """
        try:
            cursor = self.connection.cursor()
            cursor.execute(query)
            result = cursor.fetchall()
            data = pd.DataFrame(result, columns=["league_id", "total_def_actions", "total_matches"])
            logger.info(f"Successfully retrieved {len(data)} league defensive actions records.")
            return data
        except Exception as e:
            logger.error(f"Error retrieving league defensive actions: {e}")
            raise
        finally:
            cursor.close()

    def calculate_metrics(self, data):
        """
        Compute league-level defensive actions metric.
        """
        logger.info("Calculating league-level defensive actions metric.")
        for _, row in data.iterrows():
            logger.info(
                f"Calculating for League ID: {row['league_id']}, Total Actions: {row['total_def_actions']}, Total Matches: {row['total_matches']}")

        data["league_def_actions"] = data.apply(
            lambda row: row["total_def_actions"] / row["total_matches"] if row["total_matches"] > 0 else 0, axis=1
        )

        for _, row in data.iterrows():
            logger.info(
                f"Computed League ID: {row['league_id']}, League Defensive Actions: {row['league_def_actions']}")

        return data[["league_id", "league_def_actions"]]

    def store_metrics(self, data):
        """
        Store computed metrics in the database, ensuring updates for existing records.
        """
        logger.info("Storing league defensive actions metrics in the database.")
        query = """
           INSERT INTO league_metrics (league_id, metric_name, metric_value, calculated_at)
           VALUES (%s, %s, %s, NOW())
           ON DUPLICATE KEY UPDATE metric_value = VALUES(metric_value), calculated_at = NOW();
           """
        try:
            cursor = self.connection.cursor()
            for _, row in data.iterrows():
                cursor.execute(query, (row["league_id"], "league_def_actions", row["league_def_actions"]))
            self.connection.commit()
            logger.info("League defensive actions metrics successfully stored or updated in the database.")
        except Exception as e:
            logger.error(f"Error storing league metrics: {e}")
            raise
        finally:
            cursor.close()


if __name__ == "__main__":
    logger.info("Starting LeagueMetrics execution.")
    metrics = LeagueMetrics(test_mode=False)
    fetched_data = metrics.fetch_data()
    calculated_data = metrics.calculate_metrics(fetched_data)
    metrics.store_metrics(calculated_data)
    logger.info("LeagueMetrics execution completed successfully.")
