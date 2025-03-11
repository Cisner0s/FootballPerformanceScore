import requests
from urllib.parse import urljoin

import time
import logging
from seleniumbase import Driver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup

from match_data_scraper.database_connections import get_existing_match_links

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


# Función para scrapear y guardar enlaces de partidos
def scrape_and_save_links(url, file_name='match_links.txt'):
    try:
        # Parsear el HTML de la página
        soup = parse_html(url)

        # Encontrar todos los enlaces con el texto "Informe del partido"
        links = [urljoin(url, a['href']) for a in soup.find_all('a', href=True, string="Informe del partido")]

        # Obtener los enlaces ya almacenados en la base de datos
        existing_links = get_existing_match_links()

        # Agregar solo los nuevos enlaces
        new_links = [link for link in links if link not in existing_links]

        with open(file_name, 'a') as file:
            for link in new_links:
                file.write(link + '\n')

        print(f"Added {len(new_links)} new links to {file_name}.")

    except requests.RequestException as e:
        print(f"Error fetching the URL {url}: {e}")

    except Exception as e:
        print(f"An unexpected error occurred: {e}")

# Ejemplo de uso
def main():
    # Lista de URLs para scrapear
    urls = [
        'https://fbref.com/es/comps/9/Estadisticas-de-Premier-League'
    ]

    # Nombre del archivo donde se guardarán los enlaces
    file_name = 'match_links.txt'

    # Borrar el contenido del archivo antes de comenzar
    open(file_name, 'w').close()
    print(f"✅ Archivo {file_name} limpiado antes de iniciar el scraping.")

    # Iterar sobre cada URL y ejecutar la función de scraping
    for url in urls:
        try:
            scrape_and_save_links(url, file_name)
        except requests.exceptions.RequestException as e:
            print(f"Error fetching the URL {url}: {e}")

if __name__ == "__main__":
    main()
