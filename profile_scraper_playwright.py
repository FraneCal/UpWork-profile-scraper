import asyncio
import json
import os
from bs4 import BeautifulSoup
from playwright.async_api import async_playwright

PROFILE_LINKS_FILE = "profile_links.json"
PROFILE_INFO_FILE = "profile_information.json"

async def scrape_profile(page, url):
    data = {"url": url}
    try:
        await page.goto(url, timeout=60000)
        await asyncio.sleep(2)
        await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")

        html = await page.content()
        soup = BeautifulSoup(html, "html.parser")

        try:
            data["name"] = soup.find("h2", class_="d-inline vertical-align-middle m-0 h2").get_text(strip=True)
        except: data["name"] = None

        try:
            data["location"] = soup.find("span", class_="d-inline-block vertical-align-middle ellipsis", itemprop="country-name").get_text(strip=True)
        except: data["location"] = None

        try:
            data["title"] = soup.find("h2", class_="mb-0 pt-lg-2x h4").get_text(strip=True)
        except: data["title"] = None

        try:
            data["earnings"] = soup.find("div", class_="stat-amount h5").span.get_text(strip=True)
        except: data["earnings"] = None

        try:
            data["success_rate"] = soup.find("div", class_="air3-progress-circle").get_text(strip=True)
        except: data["success_rate"] = None

        try:
            data["rate_per_hour"] = soup.find("div", class_="d-flex align-items-center flex-shrink-0").get_text(strip=True)
        except: data["rate_per_hour"] = None

        try:
            data["description"] = soup.find("div", class_="air3-line-clamp-wrapper").get_text(strip=True)
        except: data["description"] = None

    except Exception as e:
        print(f"[ERROR] Failed to scrape {url}: {e}")

    return data

async def main():
    with open(PROFILE_LINKS_FILE, "r", encoding="utf-8") as f:
        profile_links = json.load(f)

    if os.path.exists(PROFILE_INFO_FILE):
        with open(PROFILE_INFO_FILE, "r", encoding="utf-8") as f:
            scraped_profiles = json.load(f)
    else:
        scraped_profiles = []

    scraped_urls = {p["url"] for p in scraped_profiles}

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context()
        page = await context.new_page()

        for i, link in enumerate(profile_links, start=1):
            if link in scraped_urls:
                print(f"[SKIP] Already scraped: {link}")
                continue

            print(f"[INFO] Scraping {i}/{len(profile_links)}: {link}")
            data = await scrape_profile(page, link)
            scraped_profiles.append(data)
            scraped_urls.add(link)

            with open(PROFILE_INFO_FILE, "w", encoding="utf-8") as f:
                json.dump(scraped_profiles, f, indent=2, ensure_ascii=False)

        await browser.close()
    print(f"[INFO] Finished scraping {len(scraped_profiles)} profiles.")

asyncio.run(main())
