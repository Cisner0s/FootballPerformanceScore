
# Football Performance Score

This project aims to calculate and display a football player's performance rating through an algorithmic scoring system that takes into account the player’s assigned role during the match (Football Performance Score). We use web scraping techniques to extract match and player data, which is processed to obtain statistics and ratings. The collected information is automatically updated after each match.

## Project Description

The Football Performance Score project gathers performance data from football players and teams through scraping from sports platforms. The collected data includes individual player statistics, team lineups, and match results. The system is designed to provide detailed analyses that help in performance evaluation.

## Features

- Automated scraping of match data.
- Data storage for processing tabular information.
- Automatic data updates after each match.
- Integration with dashboards that display lineups and player ratings.
- A module to detect roster changes and player transfers between teams.

## Project Structure

- **data/**: Contains database backups and scripts for creating and managing the database.
  - `08-01_Backup_DB`: Backup of the latest database state.
  - `create_DB`: Script for initializing the database.
  - `DatabaseCreationScript`: SQL script for generating the database.

- **docs/**: Documentation files related to database setup, design, and positional roles.
  - `Database Setup`: Step-by-step guide for setting up the database.
  - `DatabaseDesign.dbml`: Database schema design.
  - `Positions and roles`: Details of player positions and their assigned roles.

- **src/**: Source code directory, organized as follows:
  - **data_extraction/**: Contains modules for scraping, processing, and storing data.
    - `main_pipeline.py`: Main script for orchestrating the scraping process.
    - Subfolders for:
      - **scrapers/**: Modules to scrape match, team, and player data.
      - **processors/**: Code for cleaning and processing the scraped data.
      - **utils/**: Utility functions for logging and error handling.
      - **logs/**: Directory for storing logs generated during scraping processes.
  - **leagues_teams_players_scraper/**: Specific scrapers for leagues, teams, and players.
  - **match_data_scraper/**: Modules focused on extracting match-specific data.
  - **match_management/**: Contains modules for selecting a specific match.
    - `main.py`: Acts as the entry point for match-related functionalities, like selecting leagues, teams, and matches.
    - `team_match_service.py`: Encapsulates the logic for interacting with the database, which is well-organized and fits the service pattern.
    - `db_connection.py`: A standalone module for establishing database connections is a clean separation of concerns.
- **venv/**: Virtual environment setup for managing project dependencies.

## **Scraper Overview**

The scraper module is responsible for collecting data from external platforms and preparing it for analysis. It includes:

- **Main Pipeline** (`data_extraction/main_pipeline.py`)
  - Executes the full scraping process, extracting data for:
    - Leagues, teams, players, matches, and statistics.
  - It´s posible to only select one part of the scraping process.
  

- **Utilities and Logging**
  - Includes helper functions for:
    - Logging.
    - Error handling.
  - Generates detailed logs in `data_extraction/logs/` for debugging purposes.

## Requirements
- Python 3.10 or higher
- Required libraries are listed in `requirements.txt`.

## Installation Steps
1. **Clone the repository**:
   ```bash
   git clone https://gitlab.com/HP-SCDS/Observatorio/2024-2025/footballperformancescore/ule-footballperformancescore.git

2. **Navigate to the project directory**:
    ```bash
    cd ule-footballperformancescore

3. **Set up the virtual environment**:
    ```bash
    python -m venv venv
    source venv/bin/activate  # Linux/macOS
    ```
   ```bash
    venv\Scripts\activate  # Windows

4. **Install dependencies**:
    ```bash
    pip install -r requirements.txt

5. **Configure de database**:

    Use the scripts available in the `data/` directory to set up and configure the database.

## Usage

### Scraper

1. Run the main pipeline to scrape and process data (in ule-footballperformancescore\src):
    ```bash
    python -m data_extraction.main_pipeline

2. View detailed logs in the `logs/` directory for process insights.

### Match Selector
1. Run main.py to execute the script (in ule-footballperformancescore\src):
   ```bash
   python -m match_management.main

## Database Configuration

See detailed instructions for setting up the database at [`docs/database_setup.md`](docs/database_setup.md).

### Automated Pipeline

In the future of the project the pipeline automatically detects when a team plays a match and updates the data after it finishes.

## Support

If you encounter problems or have questions about the project, you can open an [issue on GitLab](https://gitlab.com/HP-SCDS/Observatorio/2024-2025/footballperformancescore/ule-footballperformancescore/-/issues) or contact us directly.

## Roadmap

### Upcoming Improvements

1. **Complete Project Definition**: Finalize and refine the ideas behind the project.
2. **UI Design**: Design the user interface.

## Contributions

We are open to contributions. If you would like to collaborate, follow these steps:

1. Fork the repository.
2. Create a new branch with your feature or fix: `git checkout -b feature/new-feature`.
3. Make your changes and push your branch: `git push origin feature/new-feature`.
4. Open a Pull Request on the main repository.

Be sure to run tests before submitting your contribution.

## Authors and Acknowledgments

- **Diego Cisneros Morales** - Lead Developer.
- **Víctor Paniagua Castro** - Project Mentor.
- **Álvaro Celada Celada** - Project Mentor.

## License

This project is licensed under the MIT License. See the `LICENSE.md` file for more details.

## Decision and Development Reports

- [1.DataSourceAnalysis.pdf](/uploads/0aca3b215f92572b90c92c90f7ee0a21/1._Data_Source_Analysis.pdf)
- [2.Pipeline Analysis.pdf](/uploads/6d9f267935ab3617b3b5fef5086f125e/2._Pipeline_Analysis.pdf)
- [3.Backlog.pdf](/uploads/1e5d2ef7097b3a393e175d32925f5105/3._Backlog.pdf)
- [4.Data Storage Strategy.pdf](/uploads/e6fade50b66188b4a4a556e8c4723d10/4._Data_storage_strategy.pdf)
- [5.Database Design.pdf](/uploads/31e081f0b3756c37d40aceff47bdd4f0/5._Database_design..pdf)
- [6.Scraping Analysis.pdf](/uploads/62e8f93ab2243d70a9a5084530888285/6._Scraping_Analysis..pdf)

## Project Status

The project is currently under active development. We are working on adding more features and improving the efficiency of automated processes. Contributions and suggestions are welcome!
