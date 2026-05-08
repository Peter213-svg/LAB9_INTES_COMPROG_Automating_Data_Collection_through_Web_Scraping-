# ==========================================
# ACTIVITY 9: WEB SCRAPING AUTOMATION
# Name: Peter John B. Intes
# Student ID: TUPM-25-3826
# ==========================================

import requests
from bs4 import BeautifulSoup
import pandas as pd
import json
import sqlite3
import re
import os
from urllib.parse import urljoin

print("\n==============================")
print("ACTIVITY 9: WEB SCRAPING LAB")
print("==============================\n")

# =====================================================
# 1. HTTP GET REQUEST
# =====================================================
print("1. HTTP GET REQUEST")

url = "https://quotes.toscrape.com/"
headers = {"User-Agent": "Mozilla/5.0"}

response = requests.get(url, headers=headers)
print("Status Code:", response.status_code)
print(response.text[:300])

# =====================================================
# 2. PARSE HTML
# =====================================================
print("\n2. PARSE HTML")

soup = BeautifulSoup(response.text, "lxml")
print("Page Title:", soup.title.text)

# =====================================================
# 3. EXTRACT QUOTES (SINGLE PAGE)
# =====================================================
print("\n3. EXTRACT DATA")

quotes_data = []

quotes = soup.find_all("div", class_="quote")

for q in quotes:
    text = q.find("span", class_="text").text
    author = q.find("small", class_="author").text

    quotes_data.append({
        "quote": text,
        "author": author
    })

print("Sample:", quotes_data[:2])

# =====================================================
# 4. PAGINATION (2 PAGES)
# =====================================================
print("\n4. PAGINATION")

all_data = []
page_url = url

for i in range(2):
    res = requests.get(page_url, headers=headers)
    soup = BeautifulSoup(res.text, "lxml")

    quotes = soup.find_all("div", class_="quote")

    for q in quotes:
        all_data.append({
            "quote": q.find("span", class_="text").text,
            "author": q.find("small", class_="author").text
        })

    next_btn = soup.find("li", class_="next")
    if next_btn:
        page_url = urljoin(url, next_btn.a["href"])
    else:
        break

print("Total quotes scraped:", len(all_data))

# =====================================================
# 5. CONVERT TO DATAFRAME
# =====================================================
print("\n5. DATAFRAME")

df = pd.DataFrame(all_data)
print(df.head())

# =====================================================
# 6. CLEAN DATA
# =====================================================
print("\n6. CLEAN DATA")

df["quote"] = df["quote"].str.replace(r"\s+", " ", regex=True)

print(df.head())

# =====================================================
# 7. SAVE CSV
# =====================================================
print("\n7. SAVE CSV")

df.to_csv("quotes.csv", index=False)
print("Saved quotes.csv")

# =====================================================
# 8. SAVE JSON
# =====================================================
print("\n8. SAVE JSON")

with open("quotes.json", "w", encoding="utf-8") as f:
    json.dump(all_data, f, indent=4, ensure_ascii=False)

print("Saved quotes.json")

# =====================================================
# 9. SAVE SQLITE
# =====================================================
print("\n9. SAVE SQLITE")

conn = sqlite3.connect("quotes.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS quotes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    quote TEXT,
    author TEXT
)
""")

cursor.execute("DELETE FROM quotes")

for item in all_data:
    cursor.execute(
        "INSERT INTO quotes (quote, author) VALUES (?, ?)",
        (item["quote"], item["author"])
    )

conn.commit()
conn.close()

print("Saved quotes.db")

# =====================================================
# 10. ERROR HANDLING TEST
# =====================================================
print("\n10. ERROR HANDLING")

test_urls = [
    "http://quotes.toscrape.com/",
    "http://httpbin.org/status/404",
    "http://thisdomaindoesnotexist.xyz"
]

for t in test_urls:
    try:
        r = requests.get(t, headers=headers, timeout=5)
        r.raise_for_status()
        print("SUCCESS:", t)

    except requests.exceptions.HTTPError:
        print("HTTP ERROR:", t)

    except requests.exceptions.ConnectionError:
        print("CONNECTION ERROR:", t)

    except requests.exceptions.Timeout:
        print("TIMEOUT:", t)

print("\n==============================")
print("ACTIVITY COMPLETE")
print("==============================")