## Create the database for Football Performance Score

### Option 1

The `DatabaseCreationScript.sql` file allows you to create the database necessary for the project.

### Requirements
- MySQL (version 5.7 or higher) or MariaDB.
- User with creation permissions (`CREATE DATABASE`).

### Execution
1. **Using MySQL CLI**:
   ```bash
   mysql -u user -p < database_setup.sql
   ```
2. **RECOMMENDED: Using phpMyAdmin**:
   - Access phpMyAdmin.
   - Go to the "Import" tab.
   - Upload the file `DatabaseCreationScript.sql` and execute.

### Option 2

The script (`createDatabase.py`) automates the creation of the database needed for the project using the `DatabaseCreationScript.sql` file.

### Requirements
- Python 3.8 or higher.
- MySQL installed and in the system PATH.
- MySQL user with creation permissions.

### Facility
1. Clone this repository:
   ```bash
   git clone https://gitlab.com/HP-SCDS/Observatorio/2024-2025/footballperformancescore/ule-footballperformancescore.git
   cd ule-footballperformancescore
   ```
2. Install the dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Execution
1. Run the script:
   ```bash
   python src/createDatabase.py
   ```
2. Enter the MySQL username and password when prompted.