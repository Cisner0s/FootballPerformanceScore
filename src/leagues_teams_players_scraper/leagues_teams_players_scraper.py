import json
import logging
import re
import time
from bs4 import BeautifulSoup
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from datetime import datetime
from database_connections import get_db_cursor, insert_league_data, get_league_from_db, insert_team_data, \
    insert_players_and_positions
from seleniumbase import Driver

logger = logging.getLogger(__name__)

# Palabras clave para verificar si la página es real
FBREF_KEYWORDS = ["Estadísticas", "Fútbol", "FBref"]

def fetch_html(url, time_between_requests=6, headless=True):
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
            return html
        else:
            raise Exception("⚠️ No se detectó contenido esperado en la página.")

    except Exception as e:
        logger.error(f"❌ Error en {url}: {e}")
        raise
    finally:
        driver.quit()


def scrape_league_data(league_url):
    # Obtener el código de la liga desde la URL
    league_code = league_url.split("/")[-1]
    print(f"Obteniendo datos de la liga {league_code} desde {league_url}...")

    # Obtener el HTML de la página
    html = fetch_html(league_url)
    print("Hasta aqui bien")
    soup = BeautifulSoup(html, "html.parser")

    # Extraer el nombre de la liga desde el <title>
    title_element = soup.find("title")
    if not title_element:
        raise ValueError("No se pudo encontrar la etiqueta <title> en el HTML.")

    title_text = title_element.text.strip()
    match = re.match(r"^(.*?)(?=\s+(Estadísticas|Stats))", title_text)
    if not match:
        raise ValueError("No se pudo extraer el nombre de la liga del título.")

    league_name = match.group(1).strip()

    # Extraer el país desde el bloque de información
    info_block = soup.find("div", id="info")
    if not info_block:
        raise ValueError("No se pudo encontrar el bloque de información en el HTML.")

    country_element = info_block.find("a", href=re.compile(r"(/pais/|/country/)") )
    if not country_element:
        raise ValueError("No se pudo encontrar el enlace del país en el bloque de información.")
    country = country_element.text.strip()

    # Extraer el enlace de la imagen de la liga
    image_element = soup.select_one("#meta .media-item.logo img")
    if not image_element:
        raise ValueError("No se pudo encontrar la imagen de la liga en el HTML.")

    image_path = image_element["src"].strip()

    # Registrar la fecha de creación (opcional, si deseas utilizarlo más adelante)
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Retornar los datos extraídos
    return league_name, league_code, country, image_path

def scrape_teams(league_url, league_id, league_code):
    print("Entrando en el scraper de equipos")

    html = fetch_html(league_url)
    soup = BeautifulSoup(html, "html.parser")
    teams = soup.select("table.stats_table tbody tr")

    error_count = 0  # Contador de errores

    for team_row in teams:
        team_data = None  # Reiniciar team_data en cada iteración
        try:
            # Procesar equipo individual
            with get_db_cursor() as (cursor, connection):
                team_data = process_team(cursor, team_row, league_id)
                connection.commit()  # Confirma cambios después de procesar cada equipo

            if not team_data:
                raise ValueError("No se pudieron procesar los datos del equipo.")

            # Procesar jugadores solo si el equipo fue procesado correctamente
            team_url = team_data["team_url"]
            process_players(team_url, team_data["team_id"], league_code)

        except Exception as e:
            print(f"Error en la base de datos: {e}")
            error_count += 1
            if error_count >= 20:
                print("Se han alcanzado 25 errores al procesar equipos. Finalizando el proceso.")
                break

def process_team(cursor, team_row, league_id):
    # Extraer datos del equipo
    team_cell = team_row.select_one("td[data-stat='team']")
    if not team_cell:
        return

    team_name = team_cell.select_one("a").text.strip()
    team_link = team_cell.select_one("a")["href"]
    team_url = f"https://fbref.com{team_link}"
    print(f"Scraping equipo: {team_name}, URL: {team_url}")

    team_html = fetch_html(team_url)
    team_soup = BeautifulSoup(team_html, "html.parser")

    team_code = team_url.split("/")[-2]
    script_tag = team_soup.find("script", type="application/ld+json")

    coach = "Unknown"
    if script_tag:
        json_data = json.loads(script_tag.string)
        coach = json_data.get("coach", {}).get("name", "Unknown")

    image_div = team_soup.find("div", {"class": "media-item logo loader"})
    image_path = image_div.find("img", {"class": "teamlogo"})["src"] if image_div else "Unknown"

    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Insertar equipo en la base de datos
    team_id = insert_team_data(cursor, league_id, team_name, team_code, coach, image_path, created_at)
    print(f"Equipo {team_name} insertado con éxito con ID {team_id}.")
    return {"team_id": team_id, "team_url": team_url}

def process_players(team_url, team_id, league_code):
    print(f"Procesando jugadores para el equipo con ID {team_id}...")

    players_urls, players_positions = extract_players_urls(team_url, league_code)

    for i, player_url in enumerate(players_urls):
        try:
            with get_db_cursor() as (cursor, connection):
                scrape_player(cursor, player_url, team_id, players_positions[i])
                connection.commit()  # Confirmar jugador por jugador
        except Exception as e:
            print(f"Error al procesar jugador {player_url}: {e}")

def extract_players_urls(url, league_code):
    response = fetch_html(url)
    soup = BeautifulSoup(response, "html.parser")

    # Seleccionar la tabla por ID y verificar su existencia
    table_id = f"stats_standard_{league_code}"
    table = soup.find("table", {"id": table_id})
    if not table:
        print("Error: No se encontró la tabla con el ID " + table_id + ". Verifica el ID y el HTML.")
        return [], []

    # Inicializar listas para URL de jugadores y posiciones
    players_urls = []
    positions_list = []

    # Iterar sobre las filas de datos (omitiendo encabezados)
    for row in table.find_all("tr")[1:]:
        try:
            # Buscar nombre del jugador y su enlace
            name_col = row.find("th", {"scope": "row"})
            if not name_col:
                continue

            player_link = name_col.find("a")
            player_url = f"https://fbref.com{player_link['href']}" if player_link else None

            # Extraer la posición del jugador
            position_col = row.find("td", {"data-stat": "position"})
            position = position_col.text.strip() if position_col else None

            if player_url:
                players_urls.append(player_url)
            positions_list.append(position)

        except Exception as e:
            print(f"Error al procesar una fila de la tabla: {e}")

    # Limpiar posiciones si es necesario
    if len(positions_list) > 2:
        positions_list = positions_list[:-2]

    return players_urls, positions_list

def scrape_player(cursor, player_url, team_id, player_position):
    print(f"Scraping datos del jugador en URL {player_url} para el equipo con ID {team_id}...")

    try:
        response = fetch_html(player_url)
        soup = BeautifulSoup(response, "html.parser")

        # Buscar JSON-LD en la página del jugador
        script_tag = soup.find("script", type="application/ld+json")
        if not script_tag:
            print(f"No se encontró el JSON-LD para el jugador en {player_url}.")
            return

        try:
            json_data = json.loads(script_tag.string)

            # Extraer datos del JSON-LD
            full_name = json_data.get("name", "").strip()
            first_name, last_name = (full_name.split(" ", 1) if " " in full_name else (full_name, ""))
            birth_date = json_data.get("birthDate", "").strip()
            #nationality = json_data.get("birthPlace", "").split(",")[-1].strip() if "," in json_data.get("birthPlace", "") else json_data.get("birthPlace", "").strip()
            # Extraer nacionalidad desde diferentes campos
            nationality = ""#json_data.get("birthPlace", "").split(",")[-1].strip() if "," in json_data.get("birthPlace",
                                                                                                         #"") else json_data.get(
                #"birthPlace", "").strip()

            # Buscar más opciones de nacionalidad en el HTML
            if not nationality:
                # Busca etiquetas con el texto "Born:", "Nacimiento:", etc.
                keywords = ["Born:", "Nacimiento:", "Citizenship:", "Ciudadanía:", "Youth National Team:",
                            "Equipo nacional juvenil:", "National Team:", "Selección nacional:"]
                for keyword in keywords:
                    field = soup.find(string=lambda x: keyword in x if x else False)
                    if field:
                        print(f"Campo encontrado para '{keyword}': {field}")
                        sibling = field.find_next("a") or field.find_next("span")
                        if sibling:
                            nationality = sibling.text.strip()
                            break  # Salir del bucle si se encuentra nacionalidad

            # Validar si se encontró nacionalidad
            if not nationality:
                nationality = "Unknown"

            image_path = json_data.get("image", {}).get("contentUrl", "").strip()

            created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            player_code = player_url.split("/")[-2]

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

            print(f"Datos del jugador: {player_data}")

            # Insertar datos del jugador en la base de datos
            insert_players_and_positions(cursor, [player_data], player_position)

        except json.JSONDecodeError:
            print(f"Error al parsear JSON-LD para el jugador en {player_url}.")

    except Exception as e:
        print(f"Error al procesar jugador en {player_url}: {e}")

def validate_url(url):
    pattern = r"(https://fbref\.com/(es|en)/comps/\d+)"
    match = re.match(pattern, url)
    if match:
        return match.group(0)

    print("Trimming if there are extra subdirectories")
    truncated_url_match = re.search(pattern, url)
    if truncated_url_match:
        return truncated_url_match.group(0)

    raise ValueError(
        "The URL does not have the expected base format: https://fbref.com/es/comps/[league_code] or https://fbref.com/en/comps/[league_code]"
    )

def extract_league_code(url):
    return url.split("/")[-1]

def main():
    urls_list = [
        "https://fbref.com/en/comps/12/La-Liga-Stats",
    ]

    for league_url in urls_list:
        with get_db_cursor() as (cursor, connection):
            try:
                # Validar y extraer datos de la liga
                league_url = validate_url(league_url)
                league_code = extract_league_code(league_url)
                print(f"Este es el código de la liga: {league_code}")

                league_data = get_league_from_db(cursor, league_code)

                if league_data:
                    league_id = league_data[0]
                    print(f"Liga encontrada en la base de datos con ID {league_id}.")
                else:
                    print("Liga no encontrada en la base de datos. Procediendo a scrapear la información de la liga.")
                    league_name, league_code, country, image_path = scrape_league_data(league_url)
                    league_id = insert_league_data(cursor, league_name, league_code, country, image_path)
                    connection.commit()  # Commit para garantizar que la liga esté en la BD antes de procesar equipos
                    print("La liga ha sido insertada con exito.")

                print("Procesando equipos y jugadores...")
                scrape_teams(league_url, league_id, league_code)

            except ValueError as e:
                print(f"Error: {e}")
            except Exception as e:
                print(f"Error inesperado: {e}")



if __name__ == "__main__":
    main()
