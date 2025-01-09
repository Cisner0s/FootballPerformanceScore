import re
from rich.progress import Progress, BarColumn, TextColumn, TimeRemainingColumn

from data_extraction.scrapers import scrape_leagues_and_teams_main, scrape_match_links_main, scrape_matches_main
from data_extraction.utils import setup_logger
from data_extraction.utils.display_utils import display_logo

# Setup logging
logger = setup_logger("data_extraction", "data_extraction.log")

def validate_league_url(league_url):
    """
    Validate the league URL format.

    Args:
        league_url (str): The league URL to validate.

    Returns:
        str: The validated URL.

    Raises:
        ValueError: If the URL does not match the required format.
    """
    pattern = r"^https://fbref\.com/es/comps/\d+/.*"
    if not re.match(pattern, league_url):
        logger.error(f"Invalid URL format: {league_url}")
        raise ValueError(
            "The URL must start with 'https://fbref.com/es/comps/' and follow the required format."
        )
    logger.info(f"League URL validated: {league_url}")
    return league_url


def scraping_selection():
    """
       Select the scraping process.
    """
    display_logo()
    logger.info("Starting the data extraction.")

    while True:
        # Mostrar opciones al usuario
        print("\nSelect an option:")
        print("1. Run the full scraping (League -> Teams -> Players -> Matches -> Stats)")
        print("2. Scrape match links and match data (Matches -> Stats)")
        print("3. Exit")

        choice = int(input("Enter your choice (1 or 2): ").strip())

        if choice not in [1, 2, 3]:
            print("Invalid choice. Please try again.")
            continue
        else:
            return choice


def get_urls():
    """
    Prompts the user to input multiple URLs, ending with two Enter presses.

    Returns:
        list: A list of valid URLs entered by the user.
    """
    print(
        "Enter the URLs to scrape. Press Enter twice to finish inputting URLs.\n"
        "Example: https://fbref.com/es/comps/12/Estadisticas-de-La-Liga\n"
    )

    urls = []
    while True:
        url = input("Enter a URL: ").strip()
        if url == "":  # Detecta Enter vacío
            if not urls:  # Si no se han ingresado URLs previamente
                print("No URLs entered. Exiting input.")
                break
            else:
                print("URLs input complete.")
                break
        else:
            try:
                # Validar la URL (reutiliza la función validate_league_url)
                validated_url = validate_league_url(url)
                urls.append(validated_url)
                print(f"URL added: {validated_url}")
            except ValueError:
                print(f"Invalid URL format: {url}. Please try again.")

    return urls

def main_pipeline():
    """
    Main pipeline for the data extraction process.
    """
    league_url = ""
    choice = scraping_selection()

    if choice == 3:
        print("Exiting the program.")
        exit(0)

    if choice in [1, 2]:
        # Prompt the user for the URL´s
        urls = get_urls()

    with Progress(
        TextColumn("[bold blue]{task.description}[/bold blue]"),
        BarColumn(),
        "[progress.percentage]{task.percentage:>3.1f}%",
        TimeRemainingColumn(),
    ) as progress:

        if choice == 1:
            full_scraping_task = progress.add_task("Full Scraping Process...", total=5 * len(urls))
            for url in urls:
                try:
                    logger.info(f"Scraping data for URL: {url}")
                    progress.update(full_scraping_task, advance=1)

                    # Step 1: Scrape league, teams, and players
                    scrape_leagues_and_teams_main(url)
                    logger.info("Successfully scraped league, teams, and players.")
                    progress.update(full_scraping_task, advance=1)

                except Exception as e:
                    logger.error(f"Error during league, team, and player scraping for URL {url}: {e}")
                    continue

        if choice in [1, 2]:
            match_scraping_task = progress.add_task(
                "Match and Stats Scraping Process...", total=3 * len(urls)
            )
            for url in urls:
                try:
                    logger.info(f"Transforming the original URL: {url}")

                    # Transformar y validar URL de matches
                    pattern = r"(https://fbref\.com)/es/comps/(\d+)/Estadisticas-de-(.+)"
                    match = re.match(pattern, url)

                    if not match:
                        raise ValueError("The provided URL does not match the expected format.")

                    base_url = match.group(1)
                    comp_id = match.group(2)
                    league_name = match.group(3)

                    # Transformar a la URL de partidos
                    base_url_es = f"{base_url}/es/comps/{comp_id}"
                    links_url = f"{base_url_es}/horario/Resultados-y-partidos-en-{league_name}"

                    progress.update(match_scraping_task, advance=1)

                    # Scrape match links
                    scrape_match_links_main(links_url)
                    match_links_file = "match_links.txt"

                    progress.update(match_scraping_task, advance=1)

                    # Scrape match data and player statistics
                    scrape_matches_main(progress, match_links_file)
                    logger.info(f"Successfully scraped data for URL: {url}")
                    progress.update(match_scraping_task, advance=1)

                except Exception as e:
                    logger.error(f"Error during match scraping for URL {url}: {e}")
                    continue

        logger.info("Data extraction completed successfully.")

if __name__ == "__main__":
    main_pipeline()
