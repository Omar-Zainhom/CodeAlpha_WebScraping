from urllib.parse import urljoin
import requests
from bs4 import BeautifulSoup
import pandas as pd

url = "https://books.toscrape.com/"
stars = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}
rows = []

for page in range(5):
  res = requests.get(url, timeout=15)
  res.raise_for_status()

  soup = BeautifulSoup(res.text, "html.parser")
  books = soup.select("article.product_pod")

  for book in books:
    title = book.select_one("h3 a")["title"].strip()
    price_text = book.select_one("p.price_color").get_text(strip=True)
    price = float(price_text.replace("£", "").replace("Â", "").strip())

    rating_classes = book.select_one("p.star-rating").get("class", [])
    rating = next((stars[c] for c in rating_classes if c in stars), None)

    stock = book.select_one("p.instock.availability").get_text(strip=True)

    rows.append({
        "title": title,
        "price_gbp": price,
        "rating": rating,
        "availability": stock,
    })

  next_btn = soup.select_one("li.next a")
  if not next_btn:
    break
  url = urljoin(url, next_btn["href"])

df = pd.DataFrame(rows)
df.to_csv("books_data.csv", index=False, encoding="utf-8-sig")
print("Saved", len(df), "books to books_data.csv")