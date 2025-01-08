# scrapers/__init__.py
from .leagues_teams_players_scraper import main as scrape_leagues_and_teams_main
from .matches_links_scraper import main as scrape_match_links_main
from .match_scraper import main as scrape_matches_main

__all__ = [
    "scrape_leagues_and_teams_main",
    "scrape_match_links_main",
    "scrape_matches_main",
]
