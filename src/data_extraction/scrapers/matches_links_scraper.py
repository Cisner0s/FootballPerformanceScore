from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

from data_extraction.utils.log_config import setup_logger

# Configure logger for match_links_scraper
logger = setup_logger('match_links_scraper', 'match_links_scraper.log')


# Function to parse the HTML of a webpage
def parse_html(url):
    """
    Fetch and parse HTML content from a given URL.

    Args:
        url (str): The URL to fetch and parse.

    Returns:
        BeautifulSoup: Parsed HTML content.

    Raises:
        requests.exceptions.RequestException: If the request fails.
    """
    logger.info(f"Fetching URL: {url}")
    try:
        response = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'})
        response.raise_for_status()
        logger.info(f"Successfully fetched URL: {url}")
        return BeautifulSoup(response.text, 'html.parser')
    except requests.exceptions.RequestException as e:
        logger.error(f"Error fetching URL {url}: {e}")
        raise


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

    file_name = 'match_links.txt'
    logger.info("Starting match link scraping process")

    try:
        scrape_and_save_links(url, file_name)
    except requests.exceptions.RequestException as e:
        logger.error(f"Error fetching the URL {url}: {e}")

    logger.info("Finished match link scraping process")


if __name__ == "__main__":
    main()
