from urllib.parse import urljoin
import time
import requests
from bs4 import BeautifulSoup
from seleniumbase import Driver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from data_extraction.database.database_connections import get_match_links, connect_to_db
from data_extraction.utils.log_config import setup_logger

# Configure logger for match_links_scraper
logger = setup_logger('match_links_scraper', 'match_links_scraper.log')

# File names
MATCH_LINKS_FILE = 'match_links.txt'
SCRAPED_MATCHES_FILE = 'scraped_matches.txt'

# Keywords to verify if the page is real
FBREF_KEYWORDS = ["Estadísticas", "Fútbol", "FBref"]

# Function to parse the HTML of a webpage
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
            logger.info("Real FBRef content detected! Scraping should work.")
            return soup
        else:
            raise Exception("Expected content not detected on the page.")

    except Exception as e:
        logger.error(f"Error in {url}: {e}")
        raise
    finally:
        driver.quit()


# Function to scrape and save match links
def scrape_and_save_links(url, file_name='match_links.txt', scraped_file='scraped_matches.txt'):
    """
    Scrape match links from a given URL and save them to a file.

    Args:
        url (str): The URL to scrape links from.
        file_name (str): The file to save the links.
        scraped_file (str): The file that contains the previously scraped links.

    Returns:
        None
    """
    logger.info(f"Starting to scrape links from: {url}")
    try:
        # Parse the HTML of the page
        soup = parse_html(url)

        # Find all links with the text "Informe del partido"
        links = [urljoin(url, a['href']) for a in soup.find_all('a', href=True, string="Informe del partido")]

        # Read existing links to avoid duplicates
        try:
            with open(file_name, 'r') as file:
                existing_links = set(file.read().splitlines())
            logger.info(f"Read {len(existing_links)} existing links from {file_name}")
        except FileNotFoundError:
            existing_links = set()
            logger.warning(f"File {file_name} not found. Creating a new one.")

        # Read already processed links from scraped_matches.txt
        try:
            with open(scraped_file, 'r') as file:
                scraped_links = set(file.read().splitlines())
            logger.info(f"Read {len(scraped_links)} previously scraped links from {scraped_file}")
        except FileNotFoundError:
            scraped_links = set()
            logger.warning(f"File {scraped_file} not found. Assuming no scraped links.")

        # Combine existing and scraped links to avoid duplicates
        all_known_links = existing_links.union(scraped_links)

        # Add only new links
        new_links = [link for link in links if link not in all_known_links]

        with open(file_name, 'a') as file:
            for link in new_links:
                file.write(link + '\n')

        logger.info(f"Added {len(new_links)} new links to {file_name}")

    except requests.RequestException as e:
        logger.error(f"Error fetching the URL {url}: {e}")

    except Exception as e:
        logger.error(f"An unexpected error occurred: {e}")


def update_scraped_matches():
    """
    Retrieves the already inserted matches from the database and saves them to `scraped_matches.txt`.
    """
    connection = connect_to_db()

    if connection is None:
        logger.error("Unable to connect to the database. Exiting...")
        return

    try:
        cursor = connection.cursor()
        match_links = get_match_links(cursor)  # Get already inserted matches

        # Save to `scraped_matches.txt`
        with open(SCRAPED_MATCHES_FILE, 'w', encoding="utf-8") as file:
            for link in match_links:
                file.write(link + '\n')

        logger.info(f"{SCRAPED_MATCHES_FILE} successfully updated with inserted matches.")

    except Exception as e:
        logger.error(f"Error updating {SCRAPED_MATCHES_FILE}: {e}")

    finally:
        cursor.close()
        connection.close()
        logger.info("Database connection closed.")

# Main function
def main(url=None):
    """
    Main function to scrape links from URL.

    Args:
        url (str): The URL to scrape links from.
    """
    if url is None:
        print("Enter the URL containing the references to the matches:")
        url = input()

    update_scraped_matches()

    #Clean `match_links.txt` before getting new links
    open(MATCH_LINKS_FILE, 'w').close()
    logger.info(f"{MATCH_LINKS_FILE} cleaned before scraping new links.")

    logger.info("Starting match link scraping process")

    try:
        scrape_and_save_links(url, MATCH_LINKS_FILE)
    except requests.exceptions.RequestException as e:
        logger.error(f"Error fetching the URL {url}: {e}")

    logger.info("Finished match link scraping process")


if __name__ == "__main__":
    main()
