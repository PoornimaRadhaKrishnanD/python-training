import requests
from bs4 import BeautifulSoup

BASE = "https://books.toscrape.com/catalogue/"

def get_soup(url):
    r = requests.get(url, timeout=10)
    return BeautifulSoup(r.text, "html.parser")

def extract_book_details(url):
    soup = get_soup(url)

    title = soup.find("h1").get_text(strip=True)

    table = soup.find("table", {"class": "table table-striped"})
    rows = table.find_all("td")
    upc = rows[0].text
    price_excl = rows[2].text
    price_incl = rows[3].text
    tax = rows[4].text
    availability = rows[5].text.strip()

    description_tag = soup.find("div", id="product_description")
    description = description_tag.find_next("p").text if description_tag else ""

    category = soup.find("ul", class_="breadcrumb").find_all("li")[2].get_text(strip=True)

    rating = soup.find("p", class_="star-rating")["class"][1]

    return {
        "title": title,
        "upc": upc,
        "price_excl_tax": price_excl,
        "price_incl_tax": price_incl,
        "tax": tax,
        "availability": availability,
        "rating": rating,
        "description": description,
        "category": category,
        "url": url
    }
