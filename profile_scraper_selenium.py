from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from bs4 import BeautifulSoup
import json
import os
import time
import random
from selenium.webdriver.common.keys import Keys


def init_driver():
    options = Options()

    # Essential anti-detection options
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--disable-extensions")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--remote-debugging-port=9222")
    options.add_argument("--disable-features=VizDisplayCompositor")

    # Make it look more like a real browser
    options.add_argument("--start-maximized")
    options.add_argument("--disable-web-security")
    options.add_argument("--allow-running-insecure-content")
    options.add_argument("--disable-background-timer-throttling")
    options.add_argument("--disable-renderer-backgrounding")
    options.add_argument("--disable-backgrounding-occluded-windows")

    # Randomize user agent
    user_agents = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    ]
    options.add_argument(f"user-agent={random.choice(user_agents)}")

    # Exclude automation switches
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option('useAutomationExtension', False)

    # Add prefs to make it more realistic
    prefs = {
        "profile.default_content_setting_values.notifications": 2,
        "profile.default_content_settings.popups": 0,
        "profile.managed_default_content_settings.images": 2,  # Don't load images for speed
        "profile.default_content_setting_values.media_stream": 2,
    }
    options.add_experimental_option("prefs", prefs)

    driver = webdriver.Chrome(options=options)

    # Execute script to remove webdriver property
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

    # Modify other automation indicators
    driver.execute_cdp_cmd('Network.setUserAgentOverride', {
        "userAgent": driver.execute_script("return navigator.userAgent").replace("Headless", "")
    })

    # Set realistic screen size and viewport
    driver.set_window_size(1920, 1080)

    return driver


def human_like_scroll(driver):
    """Simulate human-like scrolling behavior"""
    total_height = driver.execute_script("return document.body.scrollHeight")
    current_position = 0

    while current_position < total_height:
        # Random scroll distance
        scroll_distance = random.randint(200, 600)
        current_position += scroll_distance

        driver.execute_script(f"window.scrollTo(0, {current_position});")

        # Random pause between scrolls
        time.sleep(random.uniform(0.5, 2.0))

        # Sometimes scroll back up a bit (human behavior)
        if random.choice([True, False, False, False]):  # 25% chance
            back_scroll = random.randint(50, 150)
            driver.execute_script(f"window.scrollBy(0, -{back_scroll});")
            time.sleep(random.uniform(0.3, 1.0))


def random_mouse_movements(driver):
    """Add some random mouse movements"""
    try:
        actions = ActionChains(driver)
        for _ in range(random.randint(1, 3)):
            x = random.randint(100, 800)
            y = random.randint(100, 600)
            actions.move_by_offset(x, y)
            actions.pause(random.uniform(0.5, 1.5))
        actions.perform()
    except:
        pass  # Ignore if this fails


def scrape_profile_data(driver, url, retries=3):
    data = {"url": url}
    for attempt in range(1, retries + 1):
        try:
            print(f"[INFO] Opening profile (attempt {attempt}/{retries}): {url}")

            # Add random delay before request
            time.sleep(random.uniform(2, 5))

            driver.get(url)

            # Wait for page to load
            WebDriverWait(driver, 20).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )

            # Additional wait for dynamic content
            time.sleep(random.uniform(3, 6))

            # Random mouse movements
            random_mouse_movements(driver)

            # Human-like scrolling
            human_like_scroll(driver)

            # Wait a bit more after scrolling
            time.sleep(random.uniform(2, 4))

            soup = BeautifulSoup(driver.page_source, "html.parser")

            # Extract profile data with better error handling
            try:
                name_elem = soup.find("h2", class_="d-inline vertical-align-middle m-0 h2")
                data["name"] = name_elem.get_text(strip=True) if name_elem else None
            except Exception as e:
                print(f"[WARN] Could not extract name: {e}")
                data["name"] = None

            try:
                location_elem = soup.find("span", attrs={"itemprop": "country-name"})
                data["location"] = location_elem.get_text(strip=True) if location_elem else None
            except Exception as e:
                print(f"[WARN] Could not extract location: {e}")
                data["location"] = None

            try:
                title_elem = soup.find("h2", class_="mb-0 pt-lg-2x h4")
                data["title"] = title_elem.get_text(strip=True) if title_elem else None
            except Exception as e:
                print(f"[WARN] Could not extract title: {e}")
                data["title"] = None

            try:
                earnings_elem = soup.find("div", class_="stat-amount h5")
                if earnings_elem and earnings_elem.span:
                    data["earnings"] = earnings_elem.span.get_text(strip=True)
                else:
                    data["earnings"] = None
            except Exception as e:
                print(f"[WARN] Could not extract earnings: {e}")
                data["earnings"] = None

            try:
                success_elem = soup.find("div", class_="air3-progress-circle")
                data["success_rate"] = success_elem.get_text(strip=True) if success_elem else None
            except Exception as e:
                print(f"[WARN] Could not extract success rate: {e}")
                data["success_rate"] = None

            try:
                rate_elem = soup.find("div", class_="d-flex align-items-center flex-shrink-0")
                data["rate_per_hour"] = rate_elem.get_text(strip=True) if rate_elem else None
            except Exception as e:
                print(f"[WARN] Could not extract rate: {e}")
                data["rate_per_hour"] = None

            try:
                desc_elem = soup.find("div", class_="air3-line-clamp-wrapper")
                data["description"] = desc_elem.get_text(strip=True) if desc_elem else None
            except Exception as e:
                print(f"[WARN] Could not extract description: {e}")
                data["description"] = None

            print(f"[SUCCESS] Scraped profile: {data.get('name', 'Unknown')}")
            return data

        except Exception as e:
            print(f"[WARN] Attempt {attempt} failed for {url}: {e}")
            if attempt < retries:
                print("[INFO] Retrying after delay...")
                # Longer delay before retry
                time.sleep(random.uniform(10, 20))

                # Sometimes refresh the page or navigate away and back
                if random.choice([True, False]):
                    try:
                        driver.get("https://www.upwork.com")  # Navigate to homepage
                        time.sleep(random.uniform(3, 6))
                    except:
                        pass
            else:
                print(f"[ERROR] All {retries} attempts failed for {url}")
                return data

    return data


def main():
    driver = None
    try:
        driver = init_driver()

        # Load profile links
        with open("profile_links.json", "r", encoding="utf-8") as f:
            profile_links = json.load(f)

        # Load already scraped profiles
        if os.path.exists("profile_information.json"):
            with open("profile_information.json", "r", encoding="utf-8") as f:
                scraped_profiles = json.load(f)
        else:
            scraped_profiles = []

        scraped_urls = {p["url"] for p in scraped_profiles}

        # Navigate to Upwork first to establish session
        print("[INFO] Establishing session...")
        driver.get("https://www.upwork.com")
        time.sleep(random.uniform(5, 10))

        for i, link in enumerate(profile_links, start=1):
            if link in scraped_urls:
                print(f"[SKIP] Already scraped: {link}")
                continue

            print(f"[INFO] Progress: {i}/{len(profile_links)}")
            data = scrape_profile_data(driver, link, retries=3)
            scraped_profiles.append(data)
            scraped_urls.add(link)

            # Save after each profile
            with open("profile_information.json", "w", encoding="utf-8") as f:
                json.dump(scraped_profiles, f, indent=2, ensure_ascii=False)

            print(f"[INFO] Scraped {i}/{len(profile_links)} profiles. Progress saved.")

            # Longer random delay between profiles
            delay = random.uniform(15, 30)  # Increased delay
            print(f"[INFO] Waiting {delay:.1f}s before next profile...")
            time.sleep(delay)

            # Occasionally take a longer break
            if i % 10 == 0:
                long_break = random.uniform(60, 120)  # 1-2 minute break every 10 profiles
                print(f"[INFO] Taking a longer break: {long_break:.1f}s")
                time.sleep(long_break)

    except Exception as e:
        print(f"[ERROR] Main execution failed: {e}")
    finally:
        if driver:
            driver.quit()
        print(
            f"[INFO] Finished scraping. Total saved: {len(scraped_profiles) if 'scraped_profiles' in locals() else 0} profiles.")


if __name__ == "__main__":
    main()