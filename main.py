from http.server import HTTPServer, SimpleHTTPRequestHandler
from jinja2 import Environment, FileSystemLoader, select_autoescape
import pandas
import datetime


FILE_NAME = 'wine3.xlsx'
COLUMN_NAME = 'Категория'


env = Environment(
    loader=FileSystemLoader('.'),
    autoescape=select_autoescape(['html', 'xml'])
)

template = env.get_template('template.html')


event1 = datetime.datetime(year=1920, month=1, day=1)
event2 = datetime.datetime.now()
delta = event2 - event1
years = delta.days // 365

i = years

if i % 100 in (11, 12, 13, 14):
    result = f'{i} лет'
elif i % 10 == 1:
    result = f'{i} год'
elif i % 10 in (2, 3, 4):
    result = f'{i} года'
else:
    result = f'{i} лет'


excel_data_df = pandas.read_excel(FILE_NAME)
excel_data_df = excel_data_df.fillna('')

products = {}

for category, group in excel_data_df.groupby(COLUMN_NAME, sort=False):
    products[category] = group.to_dict(orient='records')

rendered_page = template.render(
    since_year=result,
    products=products,
)


with open('index.html', 'w', encoding="utf8") as file:
    file.write(rendered_page,
               )


server = HTTPServer(('0.0.0.0', 8000), SimpleHTTPRequestHandler)
server.serve_forever()