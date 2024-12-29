import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

# Función para parsear el HTML de una página web
def parse_html(url):
    response = requests.get(url)
    response.raise_for_status()  # Lanza una excepción si la solicitud falla
    soup = BeautifulSoup(response.text, 'html.parser')
    return soup

# Función para scrapear y guardar enlaces de partidos
def scrape_and_save_links(url, file_name='match_links.txt'):
    try:
        # Parsear el HTML de la página
        soup = parse_html(url)

        # Encontrar todos los enlaces con el texto "Informe del partido"
        links = [urljoin(url, a['href']) for a in soup.find_all('a', href=True, string="Informe del partido")]

        # Leer enlaces existentes para evitar duplicados
        try:
            with open(file_name, 'r') as file:
                existing_links = set(file.read().splitlines())
        except FileNotFoundError:
            existing_links = set()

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
        'https://fbref.com/es/comps/11/horario/Resultados-y-partidos-en-Serie-A',
        'https://fbref.com/es/comps/12/horario/Resultados-y-partidos-en-La-Liga',
        'https://fbref.com/es/comps/20/horario/Resultados-y-partidos-en-Bundesliga',
        'https://fbref.com/es/comps/13/horario/Resultados-y-partidos-en-Ligue-1',
        'https://fbref.com/es/comps/9/horario/Resultados-y-partidos-en-Premier-League'
    ]

    # Nombre del archivo donde se guardarán los enlaces
    file_name = 'match_links.txt'

    # Iterar sobre cada URL y ejecutar la función de scraping
    for url in urls:
        try:
            scrape_and_save_links(url, file_name)
        except requests.exceptions.RequestException as e:
            print(f"Error fetching the URL {url}: {e}")

if __name__ == "__main__":
    main()
