import json
import re
from datetime import datetime
from data_extraction.database.database_connections import get_db_cursor, insert_league_data, get_league_from_db, insert_team_data, \
    insert_players_and_positions
from data_extraction.utils.log_config import setup_logger
import time
from bs4 import BeautifulSoup
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from seleniumbase import Driver

logger = setup_logger('league_teams_players_scraper', 'league_teams_players_scraper.log')

# Keywords to detect if the page is "real" or if we are being blocked
FBREF_KEYWORDS = ["Estadísticas", "Fútbol", "FBref"]


def fetch_html(url, time_between_requests=6, headless=True):
    time.sleep(time_between_requests)  # Wait to avoid blocks

    # Initialize the browser with SeleniumBase (bot detection evasion)
    driver = Driver(uc=True, headless=headless)

    try:
        driver.get(url)

        # Automatically accept cookies if the button is present
        try:
            cookie_button = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((By.CLASS_NAME, "osano-cm-accept-all"))
            )
            cookie_button.click()
            logger.info("Cookies accepted automatically.")
            time.sleep(2)  # Wait for cookies to apply
        except:
            logger.info("No cookie banner found or already accepted.")

        # Wait until the <body> element is present
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.TAG_NAME, "body"))
        )

        html = driver.page_source
        soup = BeautifulSoup(html, "html.parser")

        # Verify if the content is real
        full_text_lower = soup.get_text(" ").lower()
        fbref_detected = any(keyword.lower() in full_text_lower for keyword in FBREF_KEYWORDS)

        if fbref_detected:
            logger.info("FBRef content detected! Scraping should work.")
            return html
        else:
            raise Exception("Expected content not found on the page.")

    except Exception as e:
        logger.error(f"Error in {url}: {e}")
        raise
    finally:
        driver.quit()


def scrape_league_data(league_url):
    """
    Scrape league data from the given URL.

    Args:
        league_url (str): URL of the league to scrape data from.

    Returns:
        tuple: (league_name, league_code, country, image_path)

    Raises:
        ValueError: If required HTML elements cannot be found or extracted.
    """
    logger.info(f"Starting to scrape league data from URL: {league_url}")

    # Extract league code from the URL
    league_code = league_url.split("/")[-1]
    logger.info(f"Extracted league code: {league_code}")

    # Fetch the HTML content of the page
    try:
        html = fetch_html(league_url)
        logger.info("HTML content successfully fetched.")
    except Exception as e:
        logger.error(f"Failed to fetch HTML content for league URL {league_url}: {e}")
        raise

    soup = BeautifulSoup(html, "html.parser")

    # Extract league name from the <title> tag
    try:
        title_element = soup.find("title")
        if not title_element:
            raise ValueError("No <title> tag found in the HTML.")

        title_text = title_element.text.strip()
        match = re.match(r"^(.*?)(?=\s+(Estadísticas|Stats))", title_text)
        if not match:
            raise ValueError("Failed to extract league name from the title.")

        league_name = match.group(1).strip()
        logger.info(f"League name extracted: {league_name}")
    except ValueError as e:
        logger.error(f"Error extracting league name: {e}")
        raise

    # Extract country from the information block
    try:
        info_block = soup.find("div", id="info")
        if not info_block:
            raise ValueError("No 'info' block found in the HTML.")

        country_element = info_block.find("a", href=re.compile(r"(/pais/|/country/)"))
        if not country_element:
            raise ValueError("No country link found in the 'info' block.")

        country = country_element.text.strip()
        logger.info(f"Country extracted: {country}")
    except ValueError as e:
        logger.error(f"Error extracting country information: {e}")
        raise

    # Extract league image path
    try:
        image_element = soup.select_one("#meta .media-item.logo img")
        if not image_element:
            raise ValueError("No league image found in the HTML.")

        image_path = image_element["src"].strip()
        logger.info(f"League image path extracted: {image_path}")
    except ValueError as e:
        logger.error(f"Error extracting league image: {e}")
        raise

    # Record creation timestamp (optional for future use)
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    logger.debug(f"Record creation timestamp: {created_at}")

    logger.info(f"Successfully scraped league data: {league_name}, {league_code}, {country}, {image_path}")

    # Return the extracted data
    return league_name, league_code, country, image_path


def scrape_teams(league_url, league_id, league_code):
    """
    Scrape teams from a given league URL and process their data.

    Args:
        league_url (str): URL of the league to scrape teams from.
        league_id (int): ID of the league in the database.
        league_code (str): Code of the league.

    Raises:
        Exception: If a critical error occurs while processing teams or players.
    """
    logger.info("Entering team scraper.")

    # Fetch the HTML content of the league page
    try:
        html = fetch_html(league_url)
        logger.info(f"Successfully fetched HTML for league URL: {league_url}")
    except Exception as e:
        logger.error(f"Failed to fetch HTML for league URL {league_url}: {e}")
        raise

    soup = BeautifulSoup(html, "html.parser")
    teams = soup.select("table.stats_table tbody tr")
    logger.info(f"Found {len(teams)} teams to process.")

    error_count = 0  # Error counter

    for team_row in teams:
        team_data = None  # Reset team_data for each iteration
        try:
            # Process individual team
            with get_db_cursor() as (cursor, connection):
                team_data = process_team(cursor, team_row, league_id)
                connection.commit()  # Commit changes after processing each team
                logger.info(f"Successfully processed team data: {team_data}")

            if not team_data:
                raise ValueError("Team data could not be processed.")

            # Process players only if the team was successfully processed
            team_url = team_data["team_url"]
            logger.info(f"Processing players for team ID: {team_data['team_id']}, URL: {team_url}")
            process_players(team_url, team_data["team_id"], league_code)

        except Exception as e:
            logger.error(f"Error while processing team or players: {e}")
            error_count += 1
            if error_count >= 20:
                logger.critical("Reached 20 errors while processing teams. Terminating process.")
                break

    logger.info("Team scraping process completed.")


def process_team(cursor, team_row, league_id):
    """
    Process a single team from the league data.

    Args:
        cursor (sqlite3.Cursor): Database cursor for executing SQL queries.
        team_row (BeautifulSoup.Tag): HTML row containing team data.
        league_id (int): ID of the league in the database.

    Returns:
        dict: Dictionary containing team_id and team_url if successful, None otherwise.
    """
    logger.info("Starting team processing.")

    # Extract team cell from the row
    team_cell = team_row.select_one("td[data-stat='team']")
    if not team_cell:
        logger.warning("Team cell not found in the row. Skipping this team.")
        return

    # Extract team name and URL
    try:
        team_name = team_cell.select_one("a").text.strip()
        team_link = team_cell.select_one("a")["href"]
        team_url = f"https://fbref.com{team_link}"
        logger.info(f"Scraping team: {team_name}, URL: {team_url}")
    except Exception as e:
        logger.error(f"Error extracting team name or URL: {e}")
        return

    # Fetch and parse the team's HTML page
    try:
        team_html = fetch_html(team_url)
        team_soup = BeautifulSoup(team_html, "html.parser")
        logger.info(f"Successfully fetched and parsed team HTML for {team_name}.")
    except Exception as e:
        logger.error(f"Error fetching or parsing HTML for team {team_name}: {e}")
        return

    # Extract team code
    try:
        team_code = team_url.split("/")[-2]
        logger.debug(f"Extracted team code: {team_code}")
    except Exception as e:
        logger.error(f"Error extracting team code for {team_name}: {e}")
        return

    # Extract coach information from JSON-LD script
    try:
        script_tag = team_soup.find("script", type="application/ld+json")
        coach = "Unknown"
        if script_tag:
            json_data = json.loads(script_tag.string)
            coach = json_data.get("coach", {}).get("name", "Unknown")
        logger.info(f"Coach extracted for {team_name}: {coach}")
    except Exception as e:
        logger.error(f"Error extracting coach information for {team_name}: {e}")
        coach = "Unknown"

    # Extract team logo image path
    try:
        image_div = team_soup.find("div", {"class": "media-item logo loader"})
        image_path = image_div.find("img", {"class": "teamlogo"})["src"] if image_div else "Unknown"
        logger.info(f"Image path extracted for {team_name}: {image_path}")
    except Exception as e:
        logger.error(f"Error extracting image path for {team_name}: {e}")
        image_path = "Unknown"

    # Timestamp for record creation
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    logger.debug(f"Record creation timestamp: {created_at}")

    # Insert team data into the database
    try:
        team_id = insert_team_data(cursor, league_id, team_name, team_code, coach, image_path, created_at)
        logger.info(f"Team {team_name} successfully inserted with ID {team_id}.")
        return {"team_id": team_id, "team_url": team_url}
    except Exception as e:
        logger.error(f"Error inserting team data for {team_name}: {e}")
        return


def process_players(team_url, team_id, league_code):
    """
    Process players for a given team.

    Args:
        team_url (str): URL of the team to scrape players from.
        team_id (int): ID of the team in the database.
        league_code (str): Code of the league.

    Raises:
        Exception: If any critical error occurs during player processing.
    """
    logger.info(f"Processing players for team with ID {team_id}, URL: {team_url}")

    try:
        # Extract players' URLs and positions
        players_urls, players_positions = extract_players_urls(team_url, league_code)
        logger.info(f"Extracted {len(players_urls)} player URLs for team ID {team_id}")
    except Exception as e:
        logger.error(f"Error extracting player URLs and positions for team ID {team_id}: {e}")
        return

    # Iterate through each player's URL and process data
    for i, player_url in enumerate(players_urls):
        try:
            with get_db_cursor() as (cursor, connection):
                scrape_player(cursor, player_url, team_id, players_positions[i])
                connection.commit()  # Commit changes for each player
                logger.info(f"Successfully processed player {player_url} for team ID {team_id}")
        except Exception as e:
            logger.error(f"Error processing player {player_url} for team ID {team_id}: {e}")


def extract_players_urls(url, league_code):
    """
    Extract player URLs and positions from the given team page.

    Args:
        url (str): URL of the team page.
        league_code (str): Code of the league.

    Returns:
        tuple: Two lists containing player URLs and positions.
    """
    logger.info(f"Extracting player URLs and positions from URL: {url} for league code: {league_code}")

    # Fetch the HTML content of the page
    try:
        response = fetch_html(url)
        soup = BeautifulSoup(response, "html.parser")
        logger.info("HTML content successfully fetched and parsed.")
    except Exception as e:
        logger.error(f"Error fetching or parsing HTML for URL {url}: {e}")
        return [], []

    # Select the table by ID and check its existence
    table_id = f"stats_standard_{league_code}"
    table = soup.find("table", {"id": table_id})
    if not table:
        logger.error(f"Table with ID {table_id} not found. Verify the ID and the HTML structure.")
        return [], []

    # Initialize lists for player URLs and positions
    players_urls = []
    positions_list = []

    # Iterate over the table rows (skipping the header row)
    for row in table.find_all("tr")[1:]:
        try:
            # Find the player name and link
            name_col = row.find("th", {"scope": "row"})
            if not name_col:
                continue

            player_link = name_col.find("a")
            player_url = f"https://fbref.com{player_link['href']}" if player_link else None

            # Extract the player's position
            position_col = row.find("td", {"data-stat": "position"})
            position = position_col.text.strip() if position_col else None

            if player_url:
                players_urls.append(player_url)
            positions_list.append(position)

        except Exception as e:
            logger.error(f"Error processing a row in the table: {e}")

    # Clean positions if necessary
    if len(positions_list) > 2:
        positions_list = positions_list[:-2]
        logger.debug("Cleaned extra positions from the list.")

    logger.info(f"Extracted {len(players_urls)} player URLs and positions.")
    return players_urls, positions_list


def scrape_player(cursor, player_url, team_id, player_position):
    """
    Scrape data for a player from their profile page.

    Args:
        cursor (sqlite3.Cursor): Database cursor for executing SQL queries.
        player_url (str): URL of the player's profile page.
        team_id (int): ID of the team the player belongs to.
        player_position (list): Positions of the player.

    Raises:
        Exception: If critical errors occur during scraping.
    """
    logger.info(f"Scraping player data from URL {player_url} for team ID {team_id}...")

    try:
        # Fetch and parse the player's HTML page
        response = fetch_html(player_url)
        soup = BeautifulSoup(response, "html.parser")
        logger.info(f"HTML content successfully fetched for player URL {player_url}.")

        # Locate JSON-LD in the player's page
        script_tag = soup.find("script", type="application/ld+json")
        if not script_tag:
            logger.warning(f"JSON-LD not found for player at {player_url}. Skipping this player.")
            return

        try:
            json_data = json.loads(script_tag.string)

            # Extract player details from JSON-LD
            full_name = json_data.get("name", "").strip()
            first_name, last_name = (full_name.split(" ", 1) if " " in full_name else (full_name, ""))
            birth_date = json_data.get("birthDate", "").strip()

            # Extract nationality from JSON-LD or HTML
            nationality = json_data.get("birthPlace", "").split(",")[-1].strip() if "," in json_data.get("birthPlace",
                                                                                                         "") else json_data.get(
                "birthPlace", "").strip()

            if not nationality:
                keywords = ["Born:", "Nacimiento:", "Citizenship:", "Ciudadanía:", "Youth National Team:",
                            "Equipo nacional juvenil:", "National Team:", "Selección nacional:"]
                for keyword in keywords:
                    field = soup.find(string=lambda x: keyword in x if x else False)
                    if field:
                        sibling = field.find_next("a") or field.find_next("span")
                        if sibling:
                            nationality = sibling.text.strip()
                            break

            if not nationality:
                nationality = "Unknown"

            # Extract image path and other details
            image_path = json_data.get("image", {}).get("contentUrl", "").strip()
            created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            player_code = player_url.split("/")[-2]

            # Create player data dictionary
            player_data = {
                "team_id": team_id,
                "first_name": first_name,
                "last_name": last_name,
                "player_code": player_code,
                "nationality": nationality,
                "birth_date": birth_date,
                "image_path": image_path,
                "created_at": created_at,
            }

            logger.info(f"Extracted player data: {player_data}")

            # Insert player data into the database
            insert_players_and_positions(cursor, [player_data], player_position)
            logger.info(f"Player data inserted into the database for {full_name}.")

        except json.JSONDecodeError as e:
            logger.error(f"Error parsing JSON-LD for player at {player_url}: {e}")

    except Exception as e:
        logger.error(f"Error processing player at {player_url}: {e}")


def validate_url(url):
    """
    Validate and sanitize the provided URL to ensure it matches the expected format.

    Args:
        url (str): The URL to validate.

    Returns:
        str: A sanitized URL matching the expected format.

    Raises:
        ValueError: If the URL does not match the expected format.
    """
    logger.info(f"Validating URL.")
    pattern = r"(https://fbref\.com/es/comps/\d+)"

    # Check if the URL matches the expected pattern
    match = re.match(pattern, url)
    if match:
        logger.info("URL is valid and matches the expected format.")
        return match.group(0)

    logger.warning("URL does not match the exact format. Attempting to trim extra subdirectories.")

    # Attempt to truncate and sanitize the URL if it has extra subdirectories
    truncated_url_match = re.search(pattern, url)
    if truncated_url_match:
        logger.info("Successfully trimmed the URL to match the expected format.")
        return truncated_url_match.group(0)

    # Raise an error if the URL does not match even after trimming
    logger.error(
        "The URL does not match the expected base format: "
        "https://fbref.com/es/comps/[league_code] or https://fbref.com/en/comps/[league_code]."
    )
    raise ValueError(
        "The URL does not have the expected base format: https://fbref.com/es/comps/[league_code] or https://fbref.com/en/comps/[league_code]"
    )


def extract_league_code(url):
    """
    Extract the league code from the given URL.

    Args:
        url (str): The URL from which to extract the league code.

    Returns:
        str: The extracted league code.

    Raises:
        ValueError: If the URL does not contain a valid league code.
    """
    logger.info(f"Extracting league code.")

    try:
        league_code = url.split("/")[-1]
        if not league_code:
            raise ValueError("The URL does not contain a valid league code.")
        logger.info(f"Successfully extracted league code: {league_code}")
        return league_code
    except Exception as e:
        logger.error(f"Error extracting league code from URL {url}: {e}")
        raise


def main(league_url=None):
    """
    Main function to process a list of league URLs. Validates each URL, extracts league data,
    and processes teams and players.

    Args:
        league_url (str): The URL to scrape from.
    """
    if league_url is None:
        print("Enter the URL containing the reference to the league:")
        league_url = input()

    logger.info("Starting main process with league URLs.")


    logger.info(f"Processing league URL: {league_url}")

    with get_db_cursor() as (cursor, connection):
        try:
            # Validate and extract league data
            league_url = validate_url(league_url)
            logger.info(f"Validated league URL: {league_url}")

            league_code = extract_league_code(league_url)
            logger.info(f"Extracted league code: {league_code}")

            league_data = get_league_from_db(cursor, league_code)

            if league_data:
                league_id = league_data[0]
                logger.info(f"League found in the database with ID {league_id}.")
            else:
                logger.info("League not found in the database. Proceeding to scrape league data.")
                league_name, league_code, country, image_path = scrape_league_data(league_url)
                league_id = insert_league_data(cursor, league_name, league_code, country, image_path)
                connection.commit()  # Commit to ensure the league exists in the database
                logger.info(f"League successfully inserted with ID {league_id}.")

            logger.info("Processing teams and players...")
            scrape_teams(league_url, league_id, league_code)

        except ValueError as e:
            logger.error(f"Validation error: {e}")
        except Exception as e:
            logger.error(f"Unexpected error: {e}")


if __name__ == "__main__":
    main()
