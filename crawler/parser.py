from bs4 import BeautifulSoup
from urllib.parse import urljoin
from typing import Any, Dict


RATING_MAP = {
    'One': 1,
    'Two': 2,
    'Three': 3,
    'Four': 4,
    'Five': 5,
}


def parse_product_page(html: str, page_url: str, base_url: str) -> Dict[str, Any]:
    soup = BeautifulSoup(html, 'html.parser')
    product_main = soup.select_one('div.product_main')
    name = product_main.select_one('h1').get_text(strip=True) if product_main else ''

    description = None
    desc_el = soup.select_one('#product_description ~ p')
    if desc_el:
        description = desc_el.get_text(strip=True)

    category = None
    breadcrumb = soup.select('ul.breadcrumb li a')
    if len(breadcrumb) >= 3:
        category = breadcrumb[2].get_text(strip=True)

    table = {}
    for row in soup.select('table.table-striped tr'):
        th = row.select_one('th')
        td = row.select_one('td')
        if th and td:
            table[th.get_text(strip=True)] = td.get_text(strip=True)

    def parse_price(p: str | None) -> float | None:
        if not p:
            return None
        # Prices like '£53.74'
        try:
            return float(p.replace('£', '').strip())
        except Exception:
            return None

    price_excl = parse_price(table.get('Price (excl. tax)'))
    price_incl = parse_price(table.get('Price (incl. tax)'))
    availability = table.get('Availability')
    num_reviews = None
    try:
        num_reviews = int(table.get('Number of reviews')) if table.get('Number of reviews') else None
    except Exception:
        num_reviews = None

    rating = None
    rating_el = product_main.select_one('p.star-rating') if product_main else None
    if rating_el and rating_el.has_attr('class'):
        for cls in rating_el['class']:
            if cls in RATING_MAP:
                rating = RATING_MAP[cls]
                break

    image_url = None
    img = soup.select_one('div.carousel-inner img, div.item img, div.thumbnail img, div.image_container img')
    if not img:
        img = soup.select_one('div.product_page img')
    if img and img.get('src'):
        image_url = urljoin(base_url, img['src'])

    return {
        'name': name,
        'description': description,
        'category': category,
        'price_incl_tax': price_incl,
        'price_excl_tax': price_excl,
        'availability': availability,
        'num_reviews': num_reviews,
        'rating': rating,
        'image_url': image_url,
        'source_url': page_url,
        'raw_html': html,
    }


