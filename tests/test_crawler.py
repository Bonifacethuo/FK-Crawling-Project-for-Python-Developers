import pytest
from crawler.parser import parse_product_page


SAMPLE_HTML = """
<html><body>
<ul class="breadcrumb"><li><a>Home</a></li><li><a>Books</a></li><li><a>Travel</a></li></ul>
<div class="product_main">
  <h1>Sample Book</h1>
  <p class="star-rating Four"></p>
  <table class="table table-striped">
    <tr><th>Price (excl. tax)</th><td>£10.00</td></tr>
    <tr><th>Price (incl. tax)</th><td>£12.00</td></tr>
    <tr><th>Availability</th><td>In stock (20 available)</td></tr>
    <tr><th>Number of reviews</th><td>5</td></tr>
  </table>
  <div class="image_container"><img src="/media/cache/xx.jpg"/></div>
  <div id="product_description"></div>
  <p>This is a description.</p>
 </div>
</body></html>
"""


def test_parse_product_page():
    parsed = parse_product_page(SAMPLE_HTML, 'https://example.com/book.html', 'https://example.com')
    assert parsed['name'] == 'Sample Book'
    assert parsed['rating'] == 4
    assert parsed['price_excl_tax'] == 10.0
    assert parsed['price_incl_tax'] == 12.0
    assert parsed['category'] == 'Travel'
    assert parsed['description'] == 'This is a description.'
    assert parsed['image_url'] == 'https://example.com/media/cache/xx.jpg'


