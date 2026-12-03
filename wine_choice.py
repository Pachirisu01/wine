import pandas
from collections import defaultdict
from pprint import pprint


excel_data_df = pandas.read_excel('wine2.xlsx', sheet_name='Лист1')
excel_data_df = excel_data_df.fillna('')


products = defaultdict(list)

rows = excel_data_df.to_dict(orient='records')


for row in rows:
    category = row['Категория']
    products[category].append(row)

pprint(products)
