from seleniumbase import SB
from bs4 import BeautifulSoup
import time
import json
import os


def scrape_profile_data(url: str, retries: int = 3):
    """
    Scrape a single Upwork profile page with retry logic.
    """
    data = {"url": url}

    for attempt in range(1, retries + 1):
        try:
            with SB(uc=True, headless=True) as sb:
                print(f"[INFO] Opening profile (attempt {attempt}/{retries}): {url}")
                sb.uc_open_with_reconnect(url, 8)

                # Handle CAPTCHA if present
                try:
                    sb.uc_gui_click_captcha()
                    print("[INFO] CAPTCHA clicked (if present).")
                except Exception:
                    print("[INFO] CAPTCHA not found or not needed. Continuing...")

                time.sleep(2)
                sb.scroll_to_bottom()

                html = sb.get_page_source()
                soup = BeautifulSoup(html, "html.parser")

                try:
                    data["name"] = soup.find("h2", class_="d-inline vertical-align-middle m-0 h2").get_text(strip=True)
                except:
                    data["name"] = None

                try:
                    data["location"] = soup.find("span", class_="d-inline-block vertical-align-middle ellipsis",itemprop="country-name").get_text(strip=True)
                except:
                    data["location"] = None

                try:
                    data["title"] = soup.find("h2", class_="mb-0 pt-lg-2x h4").get_text(strip=True)
                except:
                    data["title"] = None

                try:
                    data["earnings"] = soup.find("div", class_="stat-amount h5").span.get_text(strip=True)
                except:
                    data["earnings"] = None

                try:
                    data["success rate"] = soup.find("div", class_="air3-progress-circle").get_text(strip=True)
                except:
                    data["success rate"] = None

                try:
                    data["rate per hour"] = soup.find("div", class_="d-flex align-items-center flex-shrink-0").get_text(strip=True)
                except:
                    data["rate per hour"] = None

                try:
                    data["description"] = soup.find("div", class_="air3-line-clamp-wrapper").get_text(strip=True)
                except:
                    data["description"] = None

                return data  # ✅ success, return results

        except Exception as e:
            print(f"[WARN] Attempt {attempt} failed for {url}: {e}")
            if attempt < retries:
                print("[INFO] Retrying...")
                time.sleep(3)  # wait before retry
            else:
                print(f"[ERROR] All {retries} attempts failed for {url}")
                return data  # return partial data with only url

    return data  # fallback in case of logic gap


if __name__ == "__main__":
    # Load links from JSON
    with open("profile_links.json", "r", encoding="utf-8") as f:
        profile_links = json.load(f)

    print(f"[INFO] Loaded {len(profile_links)} profile links from profile_links.json")

    # Load existing scraped data if file exists
    if os.path.exists("profile_information.json"):
        with open("profile_information.json", "r", encoding="utf-8") as f:
            scraped_profiles = json.load(f)
    else:
        scraped_profiles = []

    # Keep track of already scraped URLs
    scraped_urls = {p["url"] for p in scraped_profiles}

    print(f"[INFO] Already scraped {len(scraped_urls)} profiles. Skipping duplicates...")

    # Scrape profiles
    for i, link in enumerate(profile_links, start=1):
        if link in scraped_urls:
            print(f"[SKIP] Already scraped: {link}")
            continue

        data = scrape_profile_data(link, retries=3)
        scraped_profiles.append(data)
        scraped_urls.add(link)

        # Save progress after each profile
        with open("profile_information.json", "w", encoding="utf-8") as f:
            json.dump(scraped_profiles, f, indent=2, ensure_ascii=False)

        print(f"[INFO] Scraped {i}/{len(profile_links)} profiles. Progress saved.")

    print(f"[INFO] Finished scraping. Total saved: {len(scraped_profiles)} profiles.")


