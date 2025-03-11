import re
import requests
import pandas as pd
from match_data_scraper import database_connections  # Assuming this contains database management functions
import time
import logging
from seleniumbase import Driver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup

# Set options to display the entire DataFrame
pd.set_option('display.max_rows', None)
pd.set_option('display.max_columns', None)
pd.set_option('display.width', None)
pd.set_option('display.max_colwidth', None)

# Configuración de Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Palabras clave para verificar si la página es real
FBREF_KEYWORDS = ["Estadísticas", "Fútbol", "FBref"]

def parse_html(url, time_between_requests=6, headless=True):
    time.sleep(time_between_requests)  # Esperar para evitar bloqueos

    # Inicializa el navegador con SeleniumBase (sin detección de bots)
    driver = Driver(uc=True, headless=headless)

    try:
        driver.get(url)

        # Aceptar cookies automáticamente si el botón está presente
        try:
            cookie_button = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((By.CLASS_NAME, "osano-cm-accept-all"))
            )
            cookie_button.click()
            logger.info("✅ Cookies aceptadas automáticamente.")
            time.sleep(2)  # Esperar para que se apliquen las cookies
        except:
            logger.info("⚠️ No se encontró banner de cookies o ya estaba aceptado.")

        # Esperar hasta que el <body> esté presente
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.TAG_NAME, "body"))
        )

        html = driver.page_source
        soup = BeautifulSoup(html, "html.parser")

        # Verificar si el contenido es real
        full_text_lower = soup.get_text(" ").lower()
        fbref_detected = any(keyword.lower() in full_text_lower for keyword in FBREF_KEYWORDS)

        if fbref_detected:
            logger.info("✅ ¡Contenido real de FBRef detectado! El scraping debería funcionar.")
            return soup
        else:
            raise Exception("⚠️ No se detectó contenido esperado en la página.")

    except Exception as e:
        logger.error(f"❌ Error en {url}: {e}")
        raise
    finally:
        driver.quit()


def extract_teams_codes(soup):
    img_tags = soup.find_all('img', class_='teamlogo', limit=2)
    codes = []
    for img_tag in img_tags:
        src_url = img_tag.get('src', '')
        code = src_url.split('/')[-1].split('.')[0]
        codes.append(code)
    print("Alphanumeric codes:", codes)
    return codes

def extract_match_code(url):
    match = re.search(r'^https?://[^/]+/(?:[^/]+/){2}([a-zA-Z0-9]+)/', url)
    if match:
        return match.group(1)
    else:
        raise ValueError("Invalid URL format: Alphanumeric identifier not found.")

def extract_match_data(soup):
    # Extract match date
    date_tag = soup.find('div', class_='scorebox_meta')
    print(date_tag)
    if date_tag:
        date_anchor = date_tag.find('a')
        raw_date = date_anchor['href'].split('/')[-1] if date_anchor else None
        match_date = raw_date.replace('-', '/') if raw_date else None
    else:
        match_date = None

    # Extract scores
    scores = soup.select('div.scores .score')
    print(scores)
    home_score = int(scores[0].text.strip()) if len(scores) > 0 else None
    away_score = int(scores[1].text.strip()) if len(scores) > 1 else None

    # Extract stadium
    stadium_tag = soup.find('div', class_='scorebox_meta')
    if stadium_tag:
        stadium = None
        # Check if attendance or similar exists
        attendance_found = False
        for small_tag in stadium_tag.find_all('small'):
            if 'Asistencia' in small_tag.text or 'Attendance' in small_tag.text:
                attendance_found = True
                break

        if attendance_found:
            # Extract stadium considering attendance present
            for small_tag in stadium_tag.find_all('small'):
                if 'Venue:' in small_tag.find_parent('div').text or 'Sedes:' in small_tag.find_parent('div').text:
                    parent_text = small_tag.find_parent('div').text
                    stadium = parent_text.split(':')[-1].split(',')[0].strip()
                    break
        else:
            # Extract stadium assuming no attendance
            for small_tag in stadium_tag.find_all('small'):
                parent_text = small_tag.find_parent('div').text if small_tag.find_parent('div') else ''
                if ',' in small_tag.text and 'Autoridades' not in parent_text and 'Officials' not in parent_text:
                    stadium = small_tag.text.split(',')[0].strip()
                    break
    else:
        stadium = None

    return {
        "match_date": match_date,
        "home_score": home_score,
        "away_score": away_score,
        "stadium": stadium
    }

def extract_statistics(soup, table_ids):
    tables_data = {}

    for table_id in table_ids:
        table = soup.find('table', {'id': table_id})
        if table is None:
            print(f"Table with ID not found: {table_id}")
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

    return tables_data


def process_dataframe(stats, match_id):
    # Procesa las tablas de stats que terminan en '_summary'
    for table_id, df in stats.items():
        if table_id.endswith('_summary'):
            team_code = table_id.split('_')[1]
            print()
            print(f"Processing team: {team_code} from table: {table_id}")

            required_columns = ['Jugador', 'núm.', 'Posc', 'Mín', 'Gls.', 'Ass', 'TA', 'TR']
            missing_columns = [col for col in required_columns if col not in df.columns]

            if missing_columns:
                print(f"Missing columns in {table_id}: {missing_columns}")
                continue

            for _, row in df.iterrows():
                try:
                    # Extract player name and find player_id from database
                    player_name = row['Jugador'].strip()
                    player_first_name = player_name.split(' ', 1)[0]
                    player_last_name = player_name.split(' ', 1)[1] if ' ' in player_name else ''

                    if player_last_name == "jugadores" or player_last_name == "Players":
                        print("This is the table ending row.")
                        break

                    player_id = database_connections.get_player_id_by_name_and_team(player_first_name, player_last_name, team_code)

                    if not player_id:
                        raise ValueError(f"Player not found in database: {player_name} for team {team_code}")

                    # Extract jersey number
                    jersey_number = row['núm.'].strip() if 'núm.' in row else None
                    if not jersey_number or not jersey_number.isdigit():
                        raise ValueError(f"Invalid or missing jersey number for player: {player_name}")

                    # Extract positions and split if multiple
                    positions = row['Posc'].strip().split(',')

                    # Extract minutes played
                    if not row['Mín'].isdigit():
                        raise ValueError(f"Invalid or missing minutes played for player: {player_name}")
                    minutes_played = int(row['Mín'].strip())

                    # Extract goals
                    if not row['Gls.'].isdigit():
                        raise ValueError(f"Invalid or missing goals for player: {player_name}")
                    goals = int(row['Gls.'])

                    # Extract assists
                    if not row['Ass'].isdigit():
                        raise ValueError(f"Invalid or missing assists for player: {player_name}")
                    assists = int(row['Ass'])

                    # Extract yellow cards
                    if not row['TA'].isdigit():
                        raise ValueError(f"Invalid or missing yellow cards for player: {player_name}")
                    yellow_cards = int(row['TA'])

                    # Extract red cards
                    if not row['TR'].isdigit():
                        raise ValueError(f"Invalid or missing red cards for player: {player_name}")
                    red_cards = int(row['TR'])

                    print()
                    # Debugging output
                    print({
                        "player_id": player_id,
                        "jersey_number": jersey_number,
                        "positions": positions,
                        "minutes_played": minutes_played,
                        "goals": goals,
                        "assists": assists,
                        "yellow_cards": yellow_cards,
                        "red_cards": red_cards
                    })

                    stats_id = database_connections.insert_player_stats(match_id, player_id, jersey_number, positions, minutes_played, goals, assists, yellow_cards, red_cards)

                    print(f"Processed stats for player: {player_name}, team: {team_code}")

                    # Processing all the specific stats tables
                    print()
                    print("Processing Summary stats for player: " + player_name)
                    cleaned_summary_data = process_summary_data(stats, player_name, stats_id)
                    if cleaned_summary_data:
                        try:
                            database_connections.insert_summary_stats(cleaned_summary_data)
                        except Exception as e:
                            print(f"Error inserting summary stats for player {player_name}: {e}")
                    else:
                        print(f"No summary data available for player {player_name}. Skipping...")

                    print()
                    print("Processing Passing stats for player: " + player_name)
                    cleaned_passing_data = process_passing_data(stats, player_name, stats_id)
                    if cleaned_passing_data:
                        try:
                            database_connections.insert_passing_stats(cleaned_passing_data)
                        except Exception as e:
                            print(f"Error inserting passing stats for player {player_name}: {e}")
                    else:
                        print(f"No passing data available for player {player_name}. Skipping...")

                    print()
                    print("Processing Passing Type stats for player: " + player_name)
                    cleaned_pt_data = process_passing_types_data(stats, player_name, stats_id)
                    if cleaned_pt_data:
                        try:
                            database_connections.insert_passing_types_stats(cleaned_pt_data)
                        except Exception as e:
                            print(f"Error inserting Passing Type stats for player {player_name}: {e}")
                    else:
                        print(f"No Passing Type data available for player {player_name}. Skipping...")

                    print()
                    print("Processing Defensive stats for player: " + player_name)
                    cleaned_defensive_data = process_defensive_actions_data(stats, player_name, stats_id)
                    if cleaned_defensive_data:
                        try:
                            database_connections.insert_defensive_actions_stats(cleaned_defensive_data)
                        except Exception as e:
                            print(f"Error inserting Defensive stats for player {player_name}: {e}")
                    else:
                        print(f"No Defensive data available for player {player_name}. Skipping...")

                    print()
                    print("Processing Possession stats for player: " + player_name)
                    cleaned_possession_data = process_possession_data(stats, player_name, stats_id)
                    if cleaned_possession_data:
                        try:
                            database_connections.insert_possession_stats(cleaned_possession_data)
                        except Exception as e:
                            print(f"Error inserting Possession stats for player {player_name}: {e}")
                    else:
                        print(f"No Possession data available for player {player_name}. Skipping...")

                    print()
                    print("Processing Miscellaneous stats for player: " + player_name)
                    cleaned_miscellaneous_data = process_miscellaneous_data(stats, player_name, stats_id)
                    if cleaned_miscellaneous_data:
                        try:
                            database_connections.insert_miscellaneous_stats(cleaned_miscellaneous_data)
                        except Exception as e:
                            print(f"Error inserting Miscellaneous stats for player {player_name}: {e}")
                    else:
                        print(f"No Miscellaneous data available for player {player_name}. Skipping...")

                    print()
                    if "GK" in positions:
                        print(f"\nProcessing Goalkeeper stats for player: {player_name}")
                        cleaned_goalkeeper_data = process_goalkeeper_stats(stats, player_name, match_id, player_id)
                        if cleaned_goalkeeper_data:
                            try:
                                database_connections.insert_goalkeeper_stats(cleaned_goalkeeper_data)
                            except Exception as e:
                                print(f"Error inserting Goalkeeper stats for player {player_name}: {e}")
                        else:
                            print(f"No Goalkeeper data available for player {player_name}. Skipping...")

                except ValueError as e:
                    print(f"Error processing row: {e}")


def process_passing_data(stats, player_name, stats_id):
    for table_id, df in stats.items():
        if table_id.endswith('_passing'):
            team_code = table_id.split('_')[1]
            print(f"Processing passing data for team: {team_code} from table: {table_id}")

            # Ensure columns are uniquely named
            def make_unique_columns(columns):
                seen = {}
                new_columns = []
                for col in columns:
                    if col not in seen:
                        seen[col] = 0
                        new_columns.append(col)
                    else:
                        seen[col] += 1
                        new_columns.append(f"{col}.{seen[col]}")
                return new_columns

            df.columns = make_unique_columns(df.columns)
            print("Columnas renombradas:", df.columns.tolist())

            # Check for required columns
            required_columns = [
                'Jugador', 'Cmp', 'Int.', '% Cmp', 'Dist. tot.', 'Dist. prg.', 'Ass', 'xAG', 'xA', 'PC',
                '1/3', 'PPA', 'CrAP', 'PrgP', 'Cmp.1', 'Int..1', '% Cmp.1', 'Cmp.2', 'Int..2', '% Cmp.2',
                'Cmp.3', 'Int..3', '% Cmp.3'
            ]

            missing_columns = [col for col in required_columns if col not in df.columns]
            if missing_columns:
                print(f"Missing columns in {table_id}: {missing_columns}")
                continue

            try:
                # Standardize player names and filter the desired row
                df['Jugador'] = df['Jugador'].astype(str).str.strip()
                player_row = df.loc[df['Jugador'] == player_name.strip()]

                if player_row.empty:
                    print(f"No data found for player: {player_name} in team {team_code}")
                    continue

                # Extract first matching row
                row = player_row.iloc[0]
                print("Player row content:", row.to_dict())

                def parse_value(value, value_type):
                    """Helper function to parse numerical values."""
                    if pd.isna(value):
                        return None
                    value = str(value).replace(',', '').strip()
                    if value_type == "int" and value.isdigit():
                        return int(value)
                    if value_type == "float":
                        try:
                            return float(value)
                        except ValueError:
                            return None
                    return None

                # Define the columns to parse dynamically
                stats_mapping = {
                    "passes_completed": ('Cmp', "int"),  # Pases completados
                    "passes_attempted": ('Int.', "int"),  # Pases intentados
                    "pass_completion_pct": ('% Cmp', "float"),  # Porcentaje de pases completados
                    "passes_total_distance": ('Dist. tot.', "int"),  # Distancia total de los pases
                    "passes_progressive_distance": ('Dist. prg.', "int"),  # Distancia progresiva de los pases

                    # Pases por distancia
                    "passes_completed_short": ('Cmp.1', "int"),
                    "passes_attempted_short": ('Int..1', "int"),
                    "pass_completion_pct_short": ('% Cmp.1', "float"),

                    "passes_completed_medium": ('Cmp.2', "int"),
                    "passes_attempted_medium": ('Int..2', "int"),
                    "pass_completion_pct_medium": ('% Cmp.2', "float"),

                    "passes_completed_long": ('Cmp.3', "int"),
                    "passes_attempted_long": ('Int..3', "int"),
                    "pass_completion_pct_long": ('% Cmp.3', "float"),

                    # Creación de juego y asistencias
                    "expected_assisted_goals": ('xAG', "float"),
                    "expected_assists": ('xA', "float"),
                    "key_passes": ('PC', "int"),

                    # Pases avanzados
                    "passes_into_final_third": ('1/3', "int"),
                    "passes_into_penalty_area": ('PPA', "int"),
                    "crosses_into_penalty_area": ('CrAP', "int"),
                    "progressive_passes": ('PrgP', "int")
                }

                parsed_stats = {}
                for stat_name, (column, value_type) in stats_mapping.items():
                    try:
                        parsed_stats[stat_name] = parse_value(row.get(column, None), value_type)
                    except Exception as e:
                        print(f"Error parsing {stat_name} ({column}): {e}")
                        parsed_stats[stat_name] = None

                print("Parsed statistics:", parsed_stats)

                # Create a dictionary for the passing data
                passing_data = {"stats_id": stats_id}
                passing_data.update(parsed_stats)

                return passing_data

            except Exception as e:
                print(f"Error processing passing data for player {player_name}: {e}")

    return None

def process_summary_data(stats, player_name, stats_id):
    for table_id, df in stats.items():
        if table_id.endswith('_summary'):
            team_code = table_id.split('_')[1]
            print(f"Processing summary data for team: {team_code} from table: {table_id}")

            # Ensure columns are uniquely named
            def make_unique_columns(columns):
                seen = {}
                new_columns = []
                for col in columns:
                    if col not in seen:
                        seen[col] = 0
                        new_columns.append(col)
                    else:
                        seen[col] += 1
                        new_columns.append(f"{col}.{seen[col]}")
                return new_columns

            df.columns = make_unique_columns(df.columns)
            print("Columnas renombradas:", df.columns.tolist())

            # Check for required columns
            required_columns = [
                'Jugador', 'Mín', 'Gls.', 'Ass', 'TP', 'TPint', 'Dis', 'DaP', 'TA', 'TR',
                'Toques', 'Tkl', 'Int', 'Bloqueos', 'xG', 'npxG', 'xAG', 'ACT', 'ACG',
                'Cmp', 'Int.', '% Cmp', 'PrgP', 'Transportes', 'PrgC', 'Att', 'Succ'
            ]

            missing_columns = [col for col in required_columns if col not in df.columns]
            if missing_columns:
                print(f"Missing columns in {table_id}: {missing_columns}")
                continue

            try:
                # Standardize player names and filter the desired row
                df['Jugador'] = df['Jugador'].astype(str).str.strip()
                player_row = df.loc[df['Jugador'] == player_name.strip()]

                if player_row.empty:
                    print(f"No data found for player: {player_name} in team {team_code}")
                    continue

                # Extract first matching row
                row = player_row.iloc[0]
                print("Player row content:", row.to_dict())

                def parse_value(value, value_type):
                    """Helper function to parse numerical values."""
                    if pd.isna(value):
                        return None
                    value = str(value).replace(',', '').strip()
                    if value_type == "int" and value.isdigit():
                        return int(value)
                    if value_type == "float":
                        try:
                            return float(value)
                        except ValueError:
                            return None
                    return None

                # Define the columns to parse dynamically
                stats_mapping = {
                    "penalties_scored": ('TP', "int"),
                    "penalties_attempted": ('TPint', "int"),
                    "shots": ('Dis', "int"),
                    "shots_on_target": ('DaP', "int"),
                    "xG": ('xG', "float"),
                    "npxG": ('npxG', "float"),
                    "shot_creating_actions": ('ACT', "int"),
                    "goal_creating_actions": ('ACG', "int"),
                }

                parsed_stats = {}
                for stat_name, (column, value_type) in stats_mapping.items():
                    try:
                        parsed_stats[stat_name] = parse_value(row.get(column, None), value_type)
                    except Exception as e:
                        print(f"Error parsing {stat_name} ({column}): {e}")
                        parsed_stats[stat_name] = None

                print("Parsed statistics:", parsed_stats)

                # Create a dictionary for the summary data
                summary_data = {"stats_id": stats_id}
                summary_data.update(parsed_stats)

                return summary_data

            except Exception as e:
                print(f"Error processing summary data for player {player_name}: {e}")

    return None

def process_passing_types_data(stats, player_name, stats_id):
    for table_id, df in stats.items():
        if table_id.endswith('_passing_types'):
            team_code = table_id.split('_')[1]
            print(f"Processing passing types data for team: {team_code} from table: {table_id}")

            # Ensure columns are uniquely named
            def make_unique_columns(columns):
                seen = {}
                new_columns = []
                for col in columns:
                    if col not in seen:
                        seen[col] = 0
                        new_columns.append(col)
                    else:
                        seen[col] += 1
                        new_columns.append(f"{col}.{seen[col]}")
                return new_columns

            df.columns = make_unique_columns(df.columns)
            print("Columnas renombradas:", df.columns.tolist())

            # Check for required columns
            required_columns = [
                'Jugador', 'Int.', 'Balón vivo', 'Balón muerto', 'FK', 'PL', 'Camb.', 'Pcz', 'Lanz.', 'SE',
                'Dentro', 'Fuera', 'Rect.', 'Cmp', 'PA', 'Bloqueos'
            ]

            missing_columns = [col for col in required_columns if col not in df.columns]
            if missing_columns:
                print(f"Missing columns in {table_id}: {missing_columns}")
                continue

            try:
                # Standardize player names and filter the desired row
                df['Jugador'] = df['Jugador'].astype(str).str.strip()
                player_row = df.loc[df['Jugador'] == player_name.strip()]

                if player_row.empty:
                    print(f"No data found for player: {player_name} in team {team_code}")
                    continue

                # Extract first matching row
                row = player_row.iloc[0]
                print("Player row content:", row.to_dict())

                def parse_value(value, value_type):
                    """Helper function to parse numerical values."""
                    if pd.isna(value):
                        return None
                    value = str(value).replace(',', '').strip()
                    if value_type == "int" and value.isdigit():
                        return int(value)
                    if value_type == "float":
                        try:
                            return float(value)
                        except ValueError:
                            return None
                    return None

                # Define the columns to parse dynamically
                stats_mapping = {
                    "passes_live": ('Balón vivo', "int"),
                    "passes_dead": ('Balón muerto', "int"),
                    "passes_free_kicks": ('FK', "int"),
                    "through_balls": ('PL', "int"),
                    "passes_switches": ('Camb.', "int"),
                    "crosses": ('Pcz', "int"),
                    "throw_ins": ('Lanz.', "int"),
                    "corner_kicks": ('SE', "int"),
                    "corner_kicks_in": ('Dentro', "int"),
                    "corner_kicks_out": ('Fuera', "int"),
                    "corner_kicks_straight": ('Rect.', "int"),
                    "passes_completed": ('Cmp', "int"),
                    "passes_offside": ('PA', "int"),
                    "passes_blocked": ('Bloqueos', "int")
                }

                parsed_stats = {}
                for stat_name, (column, value_type) in stats_mapping.items():
                    try:
                        parsed_stats[stat_name] = parse_value(row.get(column, None), value_type)
                    except Exception as e:
                        print(f"Error parsing {stat_name} ({column}): {e}")
                        parsed_stats[stat_name] = None

                print("Parsed statistics:", parsed_stats)

                # Create a dictionary for the passing types data
                passing_types_data = {"stats_id": stats_id}
                passing_types_data.update(parsed_stats)

                return passing_types_data

            except Exception as e:
                print(f"Error processing passing types data for player {player_name}: {e}")

    return None

def process_defensive_actions_data(stats, player_name, stats_id):
    for table_id, df in stats.items():
        if table_id.endswith('_defense'):
            team_code = table_id.split('_')[1]
            print(f"Processing defensive actions data for team: {team_code} from table: {table_id}")

            # Ensure columns are uniquely named
            def make_unique_columns(columns):
                seen = {}
                new_columns = []
                for col in columns:
                    if col not in seen:
                        seen[col] = 0
                        new_columns.append(col)
                    else:
                        seen[col] += 1
                        new_columns.append(f"{col}.{seen[col]}")
                return new_columns

            df.columns = make_unique_columns(df.columns)
            print("Columnas renombradas:", df.columns.tolist())

            # Check for required columns
            required_columns = [
                'Jugador', 'Tkl', 'Att', 'TklG', '3.º def.', '3.º cent.', '3.º ataq.', 'Tkl%',
                'Pérdida', 'Bloqueos', 'Dis', 'Pases', 'Int', 'Tkl+Int', 'Desp.', 'Err'
            ]

            missing_columns = [col for col in required_columns if col not in df.columns]
            if missing_columns:
                print(f"Missing columns in {table_id}: {missing_columns}")
                continue

            try:
                # Standardize player names and filter the desired row
                df['Jugador'] = df['Jugador'].astype(str).str.strip()
                player_row = df.loc[df['Jugador'] == player_name.strip()]

                if player_row.empty:
                    print(f"No data found for player: {player_name} in team {team_code}")
                    continue

                # Extract first matching row
                row = player_row.iloc[0]
                print("Player row content:", row.to_dict())

                def parse_value(value, value_type):
                    """Helper function to parse numerical values."""
                    if pd.isna(value):
                        return None
                    value = str(value).replace(',', '').strip()
                    if value_type == "int" and value.isdigit():
                        return int(value)
                    if value_type == "float":
                        try:
                            return float(value)
                        except ValueError:
                            return None
                    return None

                # Define the columns to parse dynamically
                stats_mapping = {
                    "tackles": ('Tkl', "int"),
                    "tackles_won": ('TklG', "int"),
                    "tackles_def_3rd": ('3.º def.', "int"),
                    "tackles_mid_3rd": ('3.º cent.', "int"),
                    "tackles_att_3rd": ('3.º ataq.', "int"),
                    "challenge_won": ('Tkl.1', "int"),
                    "challenges": ('Att', "int"),
                    "challenge_tackles_pct": ('Tkl%', "float"),
                    "challenges_lost": ('Pérdida', "int"),
                    "blocks": ('Bloqueos', "int"),
                    "blocked_shots": ('Dis', "int"),
                    "blocked_passes": ('Pases', "int"),
                    "interceptions": ('Int', "int"),
                    "tackles_interceptions": ('Tkl+Int', "int"),
                    "clearances": ('Desp.', "int"),
                    "errors": ('Err', "int")
                }

                parsed_stats = {}
                for stat_name, (column, value_type) in stats_mapping.items():
                    try:
                        parsed_stats[stat_name] = parse_value(row.get(column, None), value_type)
                    except Exception as e:
                        print(f"Error parsing {stat_name} ({column}): {e}")
                        parsed_stats[stat_name] = None

                print("Parsed statistics:", parsed_stats)

                # Create a dictionary for the defensive actions data
                defensive_data = {"stats_id": stats_id}
                defensive_data.update(parsed_stats)

                return defensive_data

            except Exception as e:
                print(f"Error processing defensive actions data for player {player_name}: {e}")

    return None

def process_possession_data(stats, player_name, stats_id):
    for table_id, df in stats.items():
        if table_id.endswith('_possession'):
            team_code = table_id.split('_')[1]
            print(f"Processing possession data for team: {team_code} from table: {table_id}")

            # Ensure columns are uniquely named
            def make_unique_columns(columns):
                seen = {}
                new_columns = []
                for col in columns:
                    if col not in seen:
                        seen[col] = 0
                        new_columns.append(col)
                    else:
                        seen[col] += 1
                        new_columns.append(f"{col}.{seen[col]}")
                return new_columns

            df.columns = make_unique_columns(df.columns)
            print("Columnas renombradas:", df.columns.tolist())

            # Check for required columns
            required_columns = [
                'Jugador', 'Toques', 'Def. pen.', '3.º def.', '3.º cent.', '3.º ataq.', 'Ataq. pen.',
                'Balón vivo', 'Att', 'Succ', 'Exitosa%', 'Tkld', 'Tkld%', 'Transportes', 'Dist. tot.',
                'Dist. prg.', 'PrgC', '1/3', 'TAP', 'Errores de control', 'Des', 'Rec', 'PrgR'
            ]

            missing_columns = [col for col in required_columns if col not in df.columns]
            if missing_columns:
                print(f"Missing columns in {table_id}: {missing_columns}")
                continue

            try:
                # Standardize player names and filter the desired row
                df['Jugador'] = df['Jugador'].astype(str).str.strip()
                player_row = df.loc[df['Jugador'] == player_name.strip()]

                if player_row.empty:
                    print(f"No data found for player: {player_name} in team {team_code}")
                    continue

                # Extract first matching row
                row = player_row.iloc[0]
                print("Player row content:", row.to_dict())

                def parse_value(value, value_type):
                    """Helper function to parse numerical values."""
                    if pd.isna(value):
                        return None
                    value = str(value).replace(',', '').strip()
                    if value_type == "int" and value.isdigit():
                        return int(value)
                    if value_type == "float":
                        try:
                            return float(value)
                        except ValueError:
                            return None
                    return None

                # Define the columns to parse dynamically
                stats_mapping = {
                    "touches": ('Toques', "int"),
                    "touches_def_pen_area": ('Def. pen.', "int"),
                    "touches_def_3rd": ('3.º def.', "int"),
                    "touches_mid_3rd": ('3.º cent.', "int"),
                    "touches_att_3rd": ('3.º ataq.', "int"),
                    "touches_att_pen_area": ('Ataq. pen.', "int"),
                    "touches_live_ball": ('Balón vivo', "int"),
                    "take_ons_attempted": ('Att', "int"),
                    "take_ons_successful": ('Succ', "int"),
                    "take_ons_successful_pct": ('Exitosa%', "float"),
                    "take_ons_tackled": ('Tkld', "int"),
                    "take_ons_tackled_pct": ('Tkld%', "float"),
                    "carries": ('Transportes', "int"),
                    "carries_distance": ('Dist. tot.', "int"),
                    "carries_progressive_distance": ('Dist. prg.', "int"),
                    "progressive_carries": ('PrgC', "int"),
                    "carries_into_final_third": ('1/3', "int"),
                    "carries_into_penalty_area": ('TAP', "int"),
                    "miscontrols": ('Errores de control', "int"),
                    "dispossessed": ('Des', "int"),
                    "passes_received": ('Rec', "int"),
                    "progressive_passes_received": ('PrgR', "int")
                }

                parsed_stats = {}
                for stat_name, (column, value_type) in stats_mapping.items():
                    try:
                        parsed_stats[stat_name] = parse_value(row.get(column, None), value_type)
                    except Exception as e:
                        print(f"Error parsing {stat_name} ({column}): {e}")
                        parsed_stats[stat_name] = None

                print("Parsed statistics:", parsed_stats)

                # Create a dictionary for the possession data
                possession_data = {"stats_id": stats_id}
                possession_data.update(parsed_stats)

                return possession_data

            except Exception as e:
                print(f"Error processing possession data for player {player_name}: {e}")

    return None

def process_miscellaneous_data(stats, player_name, stats_id):
    for table_id, df in stats.items():
        if table_id.endswith('_misc'):
            team_code = table_id.split('_')[1]
            print(f"Processing miscellaneous data for team: {team_code} from table: {table_id}")

            # Ensure columns are uniquely named
            def make_unique_columns(columns):
                seen = {}
                new_columns = []
                for col in columns:
                    if col not in seen:
                        seen[col] = 0
                        new_columns.append(col)
                    else:
                        seen[col] += 1
                        new_columns.append(f"{col}.{seen[col]}")
                return new_columns

            df.columns = make_unique_columns(df.columns)
            print("Columnas renombradas:", df.columns.tolist())

            # Check for required columns
            required_columns = [
                'Jugador', 'TA', 'TR', '2a amarilla', 'Fls', 'FR', 'PA', 'Pcz', 'Int', 'TklG',
                'Penal ejecutado', 'Penal concedido', 'GC', 'Recup.', 'Ganados', 'Perdidos', '% de ganados'
            ]

            missing_columns = [col for col in required_columns if col not in df.columns]
            if missing_columns:
                print(f"Missing columns in {table_id}: {missing_columns}")
                continue

            try:
                # Standardize player names and filter the desired row
                df['Jugador'] = df['Jugador'].astype(str).str.strip()
                player_row = df.loc[df['Jugador'] == player_name.strip()]

                if player_row.empty:
                    print(f"No data found for player: {player_name} in team {team_code}")
                    continue

                # Extract first matching row
                row = player_row.iloc[0]
                print("Player row content:", row.to_dict())

                def parse_value(value, value_type):
                    """Helper function to parse numerical values."""
                    if pd.isna(value):
                        return None
                    value = str(value).replace(',', '').strip()
                    if value_type == "int" and value.isdigit():
                        return int(value)
                    if value_type == "float":
                        try:
                            return float(value)
                        except ValueError:
                            return None
                    return None

                # Define the columns to parse dynamically
                stats_mapping = {
                    "cards_yellow_red": ('2a amarilla', "int"),
                    "fouls_committed": ('Fls', "int"),
                    "fouls_drawn": ('FR', "int"),
                    "offsides": ('PA', "int"),
                    "penalty_kicks_won": ('Penal ejecutado', "int"),
                    "penalty_kicks_conceded": ('Penal concedido', "int"),
                    "own_goals": ('GC', "int"),
                    "ball_recoveries": ('Recup.', "int"),
                    "aerials_won": ('Ganados', "int"),
                    "aerials_lost": ('Perdidos', "int"),
                    "aerials_won_pct": ('% de ganados', "float")
                }

                parsed_stats = {}
                for stat_name, (column, value_type) in stats_mapping.items():
                    try:
                        parsed_stats[stat_name] = parse_value(row.get(column, None), value_type)
                    except Exception as e:
                        print(f"Error parsing {stat_name} ({column}): {e}")
                        parsed_stats[stat_name] = None

                print("Parsed statistics:", parsed_stats)

                # Create a dictionary for the miscellaneous data
                miscellaneous_data = {"stats_id": stats_id}
                miscellaneous_data.update(parsed_stats)

                return miscellaneous_data

            except Exception as e:
                print(f"Error processing miscellaneous data for player {player_name}: {e}")

    return None

def process_goalkeeper_stats(stats, player_name, match_id, player_id):
    for table_id, df in stats.items():
        if table_id.startswith('keeper_stats_'):
            print(f"Processing goalkeeper stats from table: {table_id}")

            # Ensure columns are uniquely named
            def make_unique_columns(columns):
                seen = {}
                new_columns = []
                for col in columns:
                    if col not in seen:
                        seen[col] = 0
                        new_columns.append(col)
                    else:
                        seen[col] += 1
                        new_columns.append(f"{col}.{seen[col]}")
                return new_columns

            df.columns = make_unique_columns(df.columns)
            print("Columnas renombradas:", df.columns.tolist())

            # Check for required columns
            required_columns = [
                'Jugador', 'Mín', 'DaPC', 'GC', 'Salvadas', '% Salvadas', 'PSxG', 'Cmp', 'Int.',
                '% Cmp', 'Att (GK)', 'TI', '%deLanzamientos', 'Long. prom.', 'Int.', '%deLanzamientos',
                'Long. prom.', 'Opp', 'Stp', '% de Stp', 'Núm. de OPA', 'DistProm.'
            ]

            missing_columns = [col for col in required_columns if col not in df.columns]
            if missing_columns:
                print(f"Missing columns in {table_id}: {missing_columns}")
                continue

            try:
                # Standardize player names and filter the desired row
                df['Jugador'] = df['Jugador'].astype(str).str.strip()
                player_row = df.loc[df['Jugador'] == player_name.strip()]

                if player_row.empty:
                    print(f"No data found for player: {player_name}")
                    continue

                # Extract first matching row
                row = player_row.iloc[0]
                print("Player row content:", row.to_dict())

                def parse_value(value, value_type):
                    """Helper function to parse numerical values."""
                    if pd.isna(value):
                        return None
                    value = str(value).replace(',', '').strip()
                    if value_type == "int" and value.isdigit():
                        return int(value)
                    if value_type == "float":
                        try:
                            return float(value)
                        except ValueError:
                            return None
                    return None

                # Define the columns to parse dynamically
                stats_mapping = {
                    "minutes_played": ('Mín', "int"),
                    "gk_shots_on_target_against": ('DaPC', "int"),
                    "gk_goals_against": ('GC', "int"),
                    "gk_saves": ('Salvadas', "int"),
                    "gk_save_pct": ('% Salvadas', "float"),
                    "gk_psxg": ('PSxG', "float"),
                    "gk_passes_completed_launched": ('Cmp', "int"),
                    "gk_passes_launched": ('Int.', "int"),
                    "gk_passes_pct_launched": ('% Cmp', "float"),
                    "gk_passes": ('Att (GK)', "int"),
                    "gk_passes_throws": ('TI', "int"),
                    "gk_pct_passes_launched": ('%deLanzamientos', "float"),
                    "gk_passes_length_avg": ('Long. prom.', "float"),
                    "gk_goal_kicks": ('Int..1', "int"),
                    "gk_pct_goal_kicks_launched": ('%deLanzamientos.1', "float"),
                    "gk_goal_kick_length_avg": ('Long. prom..1', "float"),
                    "gk_crosses": ('Opp', "int"),
                    "gk_crosses_stopped": ('Stp', "float"),
                    "gk_crosses_stopped_pct": ('% de Stp', "float"),
                    "gk_def_actions_outside_pen_area": ('Núm. de OPA', "int"),
                    "gk_avg_distance_def_actions": ('DistProm.', "float")
                }

                parsed_stats = {}
                for stat_name, (column, value_type) in stats_mapping.items():
                    try:
                        parsed_stats[stat_name] = parse_value(row.get(column, None), value_type)
                    except Exception as e:
                        print(f"Error parsing {stat_name} ({column}): {e}")
                        parsed_stats[stat_name] = None

                print("Parsed statistics:", parsed_stats)

                # Create a dictionary for the goalkeeper stats
                goalkeeper_data = {
                    "player_id": player_id,
                    "match_id": match_id
                }
                goalkeeper_data.update(parsed_stats)

                return goalkeeper_data

            except Exception as e:
                print(f"Error processing goalkeeper stats for player {player_name}: {e}")

    return None

def main():
    file_name = 'match_links.txt'

    # Leer enlaces desde el archivo
    try:
        with open(file_name, 'r') as file:
            links = file.read().splitlines()
    except FileNotFoundError:
        print(f"No se encontró el archivo {file_name}. Asegúrate de ejecutarlo primero para generar los enlaces.")
        return

    for index, url in enumerate(links):
        print("\n/////////////////////////////////////////////")
        print(f"Processing match URL: {url}")

        try:
            soup = parse_html(url)

        except requests.exceptions.RequestException as e:
            print(f"Error fetching the URL: {e}")
            continue

        # Aquí se usarían las funciones de extracción y procesamiento del scraper
        match_data = extract_match_data(soup)
        print(f"Match Data: {match_data}")

        codes = extract_teams_codes(soup)
        if len(codes) < 2:
            print("Error: Could not extract both team codes from the page.")
            continue

        home_team_id = database_connections.get_team_id_by_code(codes[0])
        away_team_id = database_connections.get_team_id_by_code(codes[1])
        if home_team_id is None or away_team_id is None:
            print("Error: Could not retrieve team IDs for the given codes.")
            continue

        match_code = extract_match_code(url)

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
            print(f"Match inserted with ID: {match_id}")
        else:
            print("Failed to insert match.")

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

        stats = extract_statistics(soup, table_ids)

        for table_id, df in stats.items():
            print(f"\nTable ID: {table_id}")
            if not df.empty:
                print(df)
            else:
                print("No data available for this table.")

        process_dataframe(stats, match_id)

        # Asegurar máximo 10 peticiones por minuto
        if (index + 1) % 10 == 0:
            print("Rate limit reached, waiting for 60 seconds...")
            time.sleep(60)

if __name__ == "__main__":
    main()
