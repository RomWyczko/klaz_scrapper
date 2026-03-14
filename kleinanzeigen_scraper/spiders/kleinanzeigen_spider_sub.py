import scrapy
import re
import pandas as pd


class KleinanzeigenSpider(scrapy.Spider):
    df = pd.read_excel("postal_code_location_ids.xlsx")
    location_ids = df.iloc[:, 1].tolist()
    plz = df.iloc[:, 0].tolist()

    name = "kleinanzeigen_spider_sub"
    allowed_domains = ["kleinanzeigen.de"]
    start_urls1 = [
        f"https://www.kleinanzeigen.de/s-sport-camping/{pl}/preis:800:/c230l{loc}"
        for pl, loc in zip(plz, location_ids)
    ]

    start_urls=start_urls1[1:]

    def parse_price(self, price_str):
        """Convert price string to integer."""
        if not price_str:
            return None
        cleaned = re.sub(r'[^\d,]', '', price_str).replace(',', '.')
        try:
            return int(float(cleaned))
        except ValueError:
            return None

    def parse(self, response):
        products = response.css('article.aditem')

        for product in products:
            name = product.css('a.ellipsis::text').get(default='').strip()
            price_str = product.css('.aditem-main--middle--price-shipping--price::text').get(default='').strip()
            url = response.urljoin(product.css('a.ellipsis::attr(href)').get())
            price = self.parse_price(price_str)


            # Follow listing to scrape image URLs
            yield response.follow(
                url,
                callback=self.parse_listing,
                meta={'name': name, 'price': price, 'url': url}
            )

        # Follow next page
        next_page = response.css('a.pagination-next::attr(href)').get()
        if next_page:
            yield response.follow(next_page, callback=self.parse)

    def parse_listing(self, response):
        """Scrape all gallery image URLs from the listing page"""
        image_urls = []

        date=response.css('i.icon-calendar-gray-simple + span::text').get(default='').strip()

        # Try all <img> tags, get 'src' or 'data-src'
        for img in response.css('img#viewad-image'):
            img_url = img.attrib.get('src') or img.attrib.get('data-src')
            if img_url:
                image_urls.append(response.urljoin(img_url).replace("$_59.AUTO", "$_57.AUTO"))
        views = response.css('span#viewad-cntr-num::text').get()
        yield {
            'name': response.meta['name'],
            'price': response.meta['price'],
            'desc': response.css('p#viewad-description-text::text').get(),
            'url': response.meta['url'],
            'views': views,
            'date': date,
            'image_urls': image_urls  # list of full image URLs
        }