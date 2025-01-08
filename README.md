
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

- **data_extraction/**: Scraping scripts to gather data.
- **data/**: Storage of collected data related.
- **processing/**: Code for processing and cleaning the collected data.
- **dashboards/**: Code to update visual dashboards showing player performance data.

## Installation

### Requirements

### Installation Steps

## Usage

## Database Configuration

See detailed instructions for setting up the database at [`docs/database_setup.md`](docs/database_setup.md).


### Automated Pipeline

The pipeline automatically detects when a team plays a match and updates the data after it finishes.

## Support

If you encounter problems or have questions about the project, you can open an [issue on GitLab](https://gitlab.com/HP-SCDS/Observatorio/2024-2025/footballperformancescore/ule-footballperformancescore/-/issues) or contact us directly.

## Roadmap

### Upcoming Improvements

1. **Scraping Implementation**: Develop the necessary code for scraping data.
2. **Complete Project Definition**: Finalize and refine the ideas behind the project.
3. **UI Design**: Design the user interface.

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

## Project Status

The project is currently under active development. We are working on adding more features and improving the efficiency of automated processes. Contributions and suggestions are welcome!
