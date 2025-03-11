import os
import re
from rich.progress import Progress
from seleniumbase import Driver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import pandas as pd

from data_extraction.database import database_connections
from data_extraction.processors.data_processors import (
    process_summary_data,
    process_passing_data,
    process_passing_types_data,
    process_defensive_actions_data,
    process_possession_data,
    process_miscellaneous_data,
    process_goalkeeper_stats,
)
from data_extraction.utils.log_config import setup_logger
import requests
import time
from bs4 import BeautifulSoup

# Configure logger for this module
logger = setup_logger('match_scraper', 'match_scraper.log')

# Set options to display the entire DataFrame
pd.set_option('display.max_rows', None)
pd.set_option('display.max_columns', None)
pd.set_option('display.width', None)
pd.set_option('display.max_colwidth', None)

# Keywords to verify if the page is real
FBREF_KEYWORDS = ["Estadísticas", "Fútbol", "FBref"]

def parse_html(url, time_between_requests=6, headless=True):
    time.sleep(time_between_requests)  # Wait to avoid blocks

    # Initialize the browser with SeleniumBase (bot detection bypass)
    driver = Driver(uc=True, headless=headless)

    try:
        driver.get(url)

        # Automatically accept cookies if the button is present
        try:
            cookie_button = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((By.CLASS_NAME, "osano-cm-accept-all"))
            )
            cookie_button.click()
            logger.info("Cookies automatically accepted.")
            time.sleep(2)  # Wait for cookies to apply
        except:
            logger.info("No cookie banner found or already accepted.")

        # Wait until the <body> is present
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.TAG_NAME, "body"))
        )

        html = driver.page_source
        soup = BeautifulSoup(html, "html.parser")

        # Verify if the content is real
        full_text_lower = soup.get_text(" ").lower()
        fbref_detected = any(keyword.lower() in full_text_lower for keyword in FBREF_KEYWORDS)

        if fbref_detected:
            logger.info("Real FBRef content detected. Scraping should work.")
            return soup
        else:
            raise Exception("Expected content not detected on the page.")

    except Exception as e:
        logger.error(f"Error in {url}: {e}")
        raise
    finally:
        driver.quit()


def extract_teams_codes(soup):
    """
    Extract team codes from the soup object.

    Args:
        soup (BeautifulSoup): Parsed HTML of the match page.

    Returns:
        list: List of extracted team codes.
    """
    logger.info("Extracting team codes")
    img_tags = soup.find_all('img', class_='teamlogo', limit=2)
    codes = []
    for img_tag in img_tags:
        src_url = img_tag.get('src', '')
        code = src_url.split('/')[-1].split('.')[0]
        codes.append(code)
    logger.info(f"Alphanumeric codes extracted: {codes}")
    return codes


def extract_match_code(url):
    """
    Extract match code from the URL.

    Args:
        url (str): The URL of the match page.

    Returns:
        str: Extracted match code.

    Raises:
        ValueError: If the URL format is invalid.
    """
    logger.info(f"Extracting match code from URL: {url}")
    match = re.search(r'^https?://[^/]+/(?:[^/]+/){2}([a-zA-Z0-9]+)/', url)
    if match:
        logger.info(f"Match code extracted: {match.group(1)}")
        return match.group(1)
    else:
        logger.error("Invalid URL format: Alphanumeric identifier not found.")
        raise ValueError("Invalid URL format: Alphanumeric identifier not found.")


def extract_match_data(soup):
    """
    Extract match data including date, scores, and stadium.

    Args:
        soup (BeautifulSoup): Parsed HTML of the match page.

    Returns:
        dict: Dictionary containing match data.
    """
    logger.info("Extracting match data")

    # Extract match date
    date_tag = soup.find('div', class_='scorebox_meta')
    if date_tag:
        date_anchor = date_tag.find('a')
        raw_date = date_anchor['href'].split('/')[-1] if date_anchor else None
        match_date = raw_date.replace('-', '/') if raw_date else None
    else:
        match_date = None
    logger.info(f"Match date extracted: {match_date}")

    # Extract scores
    scores = soup.select('div.scores .score')
    home_score = int(scores[0].text.strip()) if len(scores) > 0 else None
    away_score = int(scores[1].text.strip()) if len(scores) > 1 else None
    logger.info(f"Scores extracted: Home {home_score}, Away {away_score}")

    # Extract stadium
    stadium_tag = soup.find('div', class_='scorebox_meta')
    stadium = None
    if stadium_tag:
        attendance_found = any('Asistencia' in small_tag.text or 'Attendance' in small_tag.text
                               for small_tag in stadium_tag.find_all('small'))
        if attendance_found:
            for small_tag in stadium_tag.find_all('small'):
                if 'Venue:' in small_tag.find_parent('div').text or 'Sedes:' in small_tag.find_parent('div').text:
                    parent_text = small_tag.find_parent('div').text
                    stadium = parent_text.split(':')[-1].split(',')[0].strip()
                    break
        else:
            for small_tag in stadium_tag.find_all('small'):
                parent_text = small_tag.find_parent('div').text if small_tag.find_parent('div') else ''
                if ',' in small_tag.text and 'Autoridades' not in parent_text and 'Officials' not in parent_text:
                    stadium = small_tag.text.split(',')[0].strip()
                    break
    logger.info(f"Stadium extracted: {stadium}")

    return {
        "match_date": match_date,
        "home_score": home_score,
        "away_score": away_score,
        "stadium": stadium
    }


def extract_statistics(soup, table_ids):
    """
    Extract statistics from tables in the soup object.

    Args:
        soup (BeautifulSoup): Parsed HTML of the match page.
        table_ids (list): List of table IDs to extract.

    Returns:
        dict: Dictionary with table IDs as keys and DataFrames as values.
    """
    logger.info("Extracting statistics from tables")
    tables_data = {}

    for table_id in table_ids:
        table = soup.find('table', {'id': table_id})
        if table is None:
            logger.warning(f"Table with ID not found: {table_id}")
            continue

        header_row = table.find_all('tr')[1]  # Verify this line if the structure differs at times
        headers = [th.get_text().strip() for th in header_row.find_all('th')]

        rows = []
        for row in table.find_all('tr')[2:]:  # Skip the first two header rows
            data = [td.get_text().strip() for td in row.find_all(['td', 'th'])]
            if len(data) == len(headers):
                rows.append(data)

        df = pd.DataFrame(rows, columns=headers)
        tables_data[table_id] = df
        logger.info(f"Table {table_id} extracted with {len(df)} rows")

    return tables_data


def process_dataframe(stats, match_id):
    for table_id, df in stats.items():
        if table_id.endswith('_summary'):
            team_code = table_id.split('_')[1]
            logger.info(f"Processing team: {team_code} from table: {table_id}")

            required_columns = ['Jugador', 'núm.', 'Posc', 'Mín', 'Gls.', 'Ass', 'TA', 'TR']
            missing_columns = [col for col in required_columns if col not in df.columns]

            if missing_columns:
                logger.warning(f"Missing columns in {table_id}: {missing_columns}")

            for _, row in df.iterrows():
                try:
                    player_name = row['Jugador'].strip()
                    player_first_name = player_name.split(' ', 1)[0]
                    player_last_name = player_name.split(' ', 1)[1] if ' ' in player_name else ''

                    if player_last_name in ["jugadores", "Players"]:
                        logger.info("This is the table ending row. Stopping processing.")
                        break

                    player_id = database_connections.get_player_id_by_name_and_team(player_first_name, player_last_name,
                                                                                    team_code)

                    if not player_id:
                        raise ValueError(f"Player not found in database: {player_name} for team {team_code}")

                    jersey_number = row['núm.'].strip() if 'núm.' in row else None
                    if not jersey_number or not jersey_number.isdigit():
                        logger.error(f"Invalid or missing jersey number for player: {player_name}")
                        jersey_number = 0

                    positions = row['Posc'].strip().split(',')

                    if not row['Mín'].isdigit():
                        logger.error(f"Invalid or missing minutes played for player: {player_name}")
                    minutes_played = int(row['Mín'].strip())

                    # Extract goals
                    if not row['Gls.'].isdigit():
                        raise logger.error(f"Invalid or missing goals for player: {player_name}")
                    goals = int(row['Gls.'])

                    # Extract assists
                    if not row['Ass'].isdigit():
                        raise logger.error(f"Invalid or missing assists for player: {player_name}")
                    assists = int(row['Ass'])

                    # Extract yellow cards
                    if not row['TA'].isdigit():
                        raise logger.error(f"Invalid or missing yellow cards for player: {player_name}")
                    yellow_cards = int(row['TA'])

                    # Extract red cards
                    if not row['TR'].isdigit():
                        raise logger.error(f"Invalid or missing red cards for player: {player_name}")
                    red_cards = int(row['TR'])

                    logger.debug({
                        "player_id": player_id,
                        "jersey_number": jersey_number,
                        "positions": positions,
                        "minutes_played": minutes_played,
                        "goals": goals,
                        "assists": assists,
                        "yellow_cards": yellow_cards,
                        "red_cards": red_cards
                    })

                    stats_id = database_connections.insert_player_stats(
                        match_id, player_id, jersey_number, positions, minutes_played, goals, assists, yellow_cards,
                        red_cards
                    )

                    logger.info(f"Processed stats for player: {player_name}, team: {team_code}")

                    summary_data = process_summary_data(stats, player_name, stats_id)
                    if summary_data:
                        database_connections.insert_summary_stats(summary_data)

                    passing_data = process_passing_data(stats, player_name, stats_id)
                    if passing_data:
                        database_connections.insert_passing_stats(passing_data)

                    passing_types_data = process_passing_types_data(stats, player_name, stats_id)
                    if passing_types_data:
                        database_connections.insert_passing_types_stats(passing_types_data)

                    defensive_data = process_defensive_actions_data(stats, player_name, stats_id)
                    if defensive_data:
                        database_connections.insert_defensive_actions_stats(defensive_data)

                    possession_data = process_possession_data(stats, player_name, stats_id)
                    if possession_data:
                        database_connections.insert_possession_stats(possession_data)

                    miscellaneous_data = process_miscellaneous_data(stats, player_name, stats_id)
                    if miscellaneous_data:
                        database_connections.insert_miscellaneous_stats(miscellaneous_data)

                    if "GK" in positions:
                        goalkeeper_data = process_goalkeeper_stats(stats, player_name, match_id, player_id)
                        if goalkeeper_data:
                            database_connections.insert_goalkeeper_stats(goalkeeper_data)

                except ValueError as e:
                    logger.error(f"Error processing player row: {e}")
                except Exception as e:
                    logger.error(f"Unexpected error: {e}")


def main(progress, file_name=None):
    """
    Main function for scraping matches. Uses a shared Progress instance.

    Args:
        progress (Progress): Shared Progress instance for updating tasks.
        file_name (str): Name of the file containing match links.
    """
    if file_name is None:
        file_name = 'match_links.txt'

    file_name = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', file_name)

    # Read links from the file.
    try:
        with open(file_name, 'r') as file:
            links = file.read().splitlines()
        logger.info(f"Loaded {len(links)} links from {file_name}")
    except FileNotFoundError:
        logger.error(f"File not found: {file_name}. Ensure it is generated first.")
        return


    # Add a new task to the shared progress instance
    task_id = progress.add_task("Scraping Matches...", total=len(links))

    for index, url in enumerate(links):
        logger.info(f"Processing match URL: {url}")

        try:
            soup = parse_html(url)
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching the URL {url}: {e}")
            progress.update(task_id, advance=1)
            continue

        # Extract match data
        match_data = extract_match_data(soup)
        logger.info(f"Match Data extracted: {match_data}")

        codes = extract_teams_codes(soup)
        if len(codes) < 2:
            logger.error("Could not extract both team codes from the page.")
            progress.update(task_id, advance=1)
            continue

        home_team_id = database_connections.get_team_id_by_code(codes[0])
        away_team_id = database_connections.get_team_id_by_code(codes[1])
        if home_team_id is None or away_team_id is None:
            logger.error(f"Could not retrieve team IDs for codes: {codes}")
            progress.update(task_id, advance=1)
            continue

        match_code = extract_match_code(url)

        # Insert match into the database
        match_id = database_connections.insert_match(
            match_code,
            home_team_id,
            away_team_id,
            match_data["match_date"],
            match_data["home_score"],
            match_data["away_score"],
            match_data["stadium"],
            url
        )

        if match_id:
            logger.info(f"Match inserted with ID: {match_id}")
        else:
            logger.error("Failed to insert match.")

        # Define table IDs for statistics
        table_ids = [
            'stats_' + codes[0] + '_summary',
            'stats_' + codes[0] + '_passing',
            'stats_' + codes[0] + '_passing_types',
            'stats_' + codes[0] + '_defense',
            'stats_' + codes[0] + '_possession',
            'stats_' + codes[0] + '_misc',
            'keeper_stats_' + codes[0],
            'stats_' + codes[1] + '_summary',
            'stats_' + codes[1] + '_passing',
            'stats_' + codes[1] + '_passing_types',
            'stats_' + codes[1] + '_defense',
            'stats_' + codes[1] + '_possession',
            'stats_' + codes[1] + '_misc',
            'keeper_stats_' + codes[1]
        ]

        # Extract and process statistics
        stats = extract_statistics(soup, table_ids)

        for table_id, df in stats.items():
            if not df.empty:
                logger.info(f"Table ID: {table_id} contains data")
            else:
                logger.warning(f"No data available for table ID: {table_id}")

        process_dataframe(stats, match_id)
        progress.update(task_id, advance=1)

        # Rate limiting: Ensure no more than 10 requests per minute
        if (index + 1) % 9 == 0:
            logger.info("Rate limit reached, waiting for 60 seconds...")
            time.sleep(60)


if __name__ == "__main__":
    main()
