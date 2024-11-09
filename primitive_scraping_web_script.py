import requests
from bs4 import BeautifulSoup
import pandas as pd

# Set options to display the entire DataFrame
pd.set_option('display.max_rows', None)
pd.set_option('display.max_columns', None)
pd.set_option('display.width', None)
pd.set_option('display.max_colwidth', None)


def main():
    # Request the URL from the user
    url = input('Enter the URL of the match you want to consult:')

    try:
        soup = parse_html(url)
    except requests.exceptions.RequestException as e:
        print(f"Error fetching the URL: {e}")
        return

    codes = extract_teams_codes(soup)
    if len(codes) < 2:
        print("Error: Could not extract both team codes from the page.")
        return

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

    # Print the tables
    for table_id, df in stats.items():
        print(f"\nTable {table_id}:\n", df)


def parse_html(url):
    response = requests.get(url)
    response.raise_for_status()  # This raises an exception if there's an error in the request
    soup = BeautifulSoup(response.text, 'html.parser')
    return soup


def extract_teams_codes(soup):
    img_tags = soup.find_all('img', class_='teamlogo', limit=2)
    codes = []
    for img_tag in img_tags:
        src_url = img_tag.get('src', '')
        code = src_url.split('/')[-1].split('.')[0]
        codes.append(code)
    print("Alphanumeric codes:", codes)
    return codes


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


if __name__ == "__main__":
    main()
