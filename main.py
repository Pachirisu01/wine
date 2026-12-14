from http.server import HTTPServer, SimpleHTTPRequestHandler
from jinja2 import Environment, FileSystemLoader, select_autoescape
import pandas
import datetime
import argparse
import os


FILE_NAME = os.getenv('WINE_DATA', 'wine3.xlsx')
COLUMN_NAME = os.getenv('WINE_COLUMN', 'Категория')
WINE_CARD_START_YEAR = 1920
HOST = os.getenv('WINE_HOST', '127.0.0.1')
PORT = int(os.getenv('WINE_PORT', 8000))
TEMPLATE_NAME = 'template.html'
OUTPUT_FILE = 'index.html'


def get_years_word(years: int) -> str:
    if years % 100 in (11, 12, 13, 14):
        return f'{years} лет'
    if years % 10 == 1:
        return f'{years} год'
    if years % 10 in (2, 3, 4):
        return f'{years} года'
    return f'{years} лет'


def get_since_year_text() -> str:
    start_date = datetime.datetime(year=WINE_CARD_START_YEAR, month=1, day=1)
    delta = datetime.datetime.now() - start_date
    years = delta.days // 365
    return get_years_word(years)


def load_products(filename: str, column: str) -> dict:
    excel_data_df = pandas.read_excel(filename).fillna('')
    products = {}
    for category, group in excel_data_df.groupby(column, sort=False):
        products[category] = group.to_dict(orient='records')
    return products


def render_page(template_name: str, context: dict) -> str:
    env = Environment(
        loader=FileSystemLoader('.'),
        autoescape=select_autoescape(['html', 'xml']),
    )
    template = env.get_template(template_name)
    return template.render(**context)


def save_html(content: str, output_file: str) -> None:
    with open(output_file, 'w', encoding='utf8') as file:
        file.write(content)


def run_server(host: str, port: int) -> None:
    server = HTTPServer((host, port), SimpleHTTPRequestHandler)
    server.serve_forever()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description='Генерирует HTML-карточку вин и поднимает локальный сервер.',
    )
    parser.add_argument(
        '--data',
        default=FILE_NAME,
        help=f'Путь к xlsx с данными (по умолчанию: {FILE_NAME})',
    )
    parser.add_argument(
        '--column',
        default=COLUMN_NAME,
        help=f'Колонка-категория в таблице (по умолчанию: {COLUMN_NAME})',
    )
    parser.add_argument(
        '--host',
        default=HOST,
        help=f'Адрес сервера (по умолчанию: {HOST})',
    )
    parser.add_argument(
        '--port',
        type=int,
        default=PORT,
        help=f'Порт сервера (по умолчанию: {PORT})',
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    products = load_products(args.data, args.column)

    rendered_page = render_page(
        TEMPLATE_NAME,
        {
            'since_year': get_since_year_text(),
            'products': products,
        },
    )

    save_html(rendered_page, OUTPUT_FILE)
    run_server(args.host, args.port)


if __name__ == '__main__':
    main()