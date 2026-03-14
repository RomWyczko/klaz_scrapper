import scrapy
import re
import pandas as pd


df = pd.read_excel("postal_code_location_ids.xlsx")
location_ids = df.iloc[:, 1].tolist()

name = "kleinanzeigen_spider"
allowed_domains = ["kleinanzeigen.de"]
start_urls = [
    f"https://www.kleinanzeigen.de/s-metalldetektor/k0l{loc}"
    for loc in location_ids
]

print(start_urls[1])