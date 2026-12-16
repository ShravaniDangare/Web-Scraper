import requests
from bs4 import BeautifulSoup
import json
import time

# Website URL
BASE_URL = "https://quotes.toscrape.com"

# HTML selectors (easy to update if website changes)
QUOTE_SELECTOR = ".quote"
TEXT_SELECTOR = ".text"
AUTHOR_SELECTOR = ".author"
TAG_SELECTOR = ".tags a.tag"

# HTTP request headers
HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; StudentWebScraper/1.0)"
}

# Store extracted records
quotes_data = []


def scrape_quotes():

    print("Starting Web Scraper...\n")

    # Fetch first 20 quotes (2 pages)
    for page in range(1, 3):

        url = f"{BASE_URL}/page/{page}/"

        print(f"Fetching: {url}")

        try:
            response = requests.get(
                url,
                headers=HEADERS,
                timeout=10
            )

            # Check HTTP response
            response.raise_for_status()

            # Parse HTML
            soup = BeautifulSoup(
                response.text,
                "html.parser"
            )

            # Extract quote containers
            quote_elements = soup.select(QUOTE_SELECTOR)

            if not quote_elements:
                print("No quotes found on this page.")
                break

            for item in quote_elements:

                # Extract quote text
                quote_element = item.select_one(TEXT_SELECTOR)

                # Extract author
                author_element = item.select_one(AUTHOR_SELECTOR)

                # Check for missing elements
                if quote_element is None or author_element is None:
                    continue

                quote_text = quote_element.get_text(strip=True)
                author_name = author_element.get_text(strip=True)

                # Extract tags
                tags = [
                    tag.get_text(strip=True)
                    for tag in item.select(TAG_SELECTOR)
                ]

                # Store clean data
                quote_record = {
                    "quote": quote_text,
                    "author": author_name,
                    "tags": tags
                }

                quotes_data.append(quote_record)

            # Wait before requesting another page
            time.sleep(1)

        except requests.exceptions.RequestException as error:
            print(f"Request error: {error}")
            break

    return quotes_data


def save_data(data):

    # Save data in JSON format
    with open("quotes.json", "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)

    # Save data in clean text format
    with open("quotes.txt", "w", encoding="utf-8") as file:

        for index, record in enumerate(data, start=1):

            file.write(f"Quote {index}\n")
            file.write(f"Quote: {record['quote']}\n")
            file.write(f"Author: {record['author']}\n")
            file.write(f"Tags: {', '.join(record['tags'])}\n")
            file.write("-" * 50 + "\n")

    print("\nData saved successfully!")
    print("Files created: quotes.json and quotes.txt")


# Main program
if __name__ == "__main__":

    scraped_data = scrape_quotes()

    # Keep only the first 20 records
    scraped_data = scraped_data[:20]

    if scraped_data:
        save_data(scraped_data)

        print(f"\nTotal records extracted: {len(scraped_data)}")

    else:
        print("No data was extracted.")
