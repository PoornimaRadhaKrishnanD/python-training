import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import os
from tqdm import tqdm

BASE_URL = "http://books.toscrape.com/"
PAGE_URL = "http://books.toscrape.com/catalogue/page-{}.html"

# Create folders if not exists
if not os.path.exists("data"):
    os.makedirs("data")

if not os.path.exists("data/images"):
    os.makedirs("data/images")

books_data = []

def download_image(img_url, filename):
    response = requests.get(img_url, timeout=15)
    if response.status_code == 200:
        with open(f"data/images/{filename}", "wb") as f:
            f.write(response.content)

def scrape_page(page_number):
    url = PAGE_URL.format(page_number)
    response = requests.get(url, timeout=15)
    
    if response.status_code != 200:
        return []

    soup = BeautifulSoup(response.text, "html.parser")
    books = soup.select(".product_pod")

    page_books = []

    for book in books:
        title = book.h3.a["title"]
        price = book.select_one(".price_color").text.strip()
        availability = book.select_one(".availability").text.strip()
        
        # Get book page link
        book_link = book.h3.a["href"].replace("../../../", "")
        full_book_url = BASE_URL + "catalogue/" + book_link
        
        # Get image URL
        img_src = book.img["src"].replace("../../", "")
        img_url = BASE_URL + img_src
        img_filename = img_src.split("/")[-1]

        download_image(img_url, img_filename)

        page_books.append({
            "title": title,
            "price": price,
            "availability": availability,
            "book_url": full_book_url,
            "image_filename": img_filename
        })

    return page_books


def scrape_all_books():
    print("Scraping all 50 pages...")
    for page in tqdm(range(1, 51)):
        try:
            books = scrape_page(page)
            books_data.extend(books)
            time.sleep(1)   # polite delay
        except Exception as e:
            print("Error:", e)
            continue

    # Save dataset
    df = pd.DataFrame(books_data)
    df.to_csv("data/books.csv", index=False)
    print("\nScraping complete!")
    print("Saved:", len(df), "books")
    print("CSV file → data/books.csv")
    print("Images → data/images/")


if __name__ == "__main__":
    scrape_all_books()
