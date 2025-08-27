from seleniumbase import SB
from bs4 import BeautifulSoup
import time
import json


def scrape_upwork_links(url: str, max_pages: int = None):
    """
    Scrape all profile links from an Upwork search result.

    :param url: Upwork talent search URL
    :param max_pages: Max number of pages to scrape (None = all)
    :return: List of profile links
    """
    all_links = []

    with SB(uc=True, headless=False) as sb:
        print("[INFO] Opening URL...")
        sb.uc_open_with_reconnect(url, 8)

        # Handle captcha if it shows
        try:
            sb.uc_gui_click_captcha()
            print("[INFO] CAPTCHA clicked.")
        except Exception:
            print("[INFO] CAPTCHA not found or not needed. Continuing...")

        page_num = 1
        while True:
            # Scroll down to load all results
            sb.scroll_to_bottom()
            time.sleep(2)

            # Parse the current page
            html = sb.get_page_source()
            soup = BeautifulSoup(html, "html.parser")

            titles = soup.find_all("h4", class_="title m-0")
            page_links = [
                f"https://www.upwork.com{t.find('a', class_='up-n-link profile-link').get('href')}"
                for t in titles if t.find("a", class_="up-n-link profile-link")
            ]

            print(f"[INFO] Page {page_num}: found {len(page_links)} links.")
            all_links.extend(page_links)

            # Stop if we reached the limit
            if max_pages and page_num >= max_pages:
                print(f"[INFO] Stopping at max_pages={max_pages}.")
                break

            # Try to click "Next Page"
            try:
                sb.click('button[data-test="next-page"]')
                page_num += 1
                print("[INFO] Going to next page...")
                time.sleep(4)
            except Exception:
                print("[INFO] No more pages. Stopping.")
                break

    return all_links


if __name__ == "__main__":
    URL = "https://www.upwork.com/nx/search/talent/?hourly_rate=20-%2a&nbs=1&nss=90&q=web%20scraping&revenue=1&top_rated_plus=yes"
    links = scrape_upwork_links(URL)

    # Save to JSON
    with open("profile_links.json", "w", encoding="utf-8") as f:
        json.dump(links, f, indent=2)

    print(f"[INFO] Scraping complete. Total links collected: {len(links)}")