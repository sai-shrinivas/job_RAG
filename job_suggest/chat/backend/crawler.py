"""LinkedIn public-jobs crawler used by the Job Suggest pipeline."""

import asyncio
import logging
import random
from dataclasses import dataclass, field
from urllib.parse import quote

from bs4 import BeautifulSoup
from playwright.async_api import async_playwright, TimeoutError as PlaywrightTimeout

log = logging.getLogger("crawler")
PLAYWRIGHT_TIMEOUT = 38_000
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
]


@dataclass
class CrawlResult:
    source: str
    detail_url: str
    listing_html: str
    detail_html: str
    raw_json: dict = field(default_factory=dict)


async def _new_context(browser):
    return await browser.new_context(
        user_agent=random.choice(USER_AGENTS),
        locale="en-IN",
        timezone_id="Asia/Kolkata",
        viewport={"width": 1365, "height": 850},
        java_script_enabled=True,
    )


async def _load_page(page, url: str, wait_selector: str = None, delay_ms: int = 2500) -> str:
    try:
        await page.goto(url, wait_until="domcontentloaded", timeout=PLAYWRIGHT_TIMEOUT)
        if wait_selector:
            try:
                await page.wait_for_selector(wait_selector, timeout=9000)
            except PlaywrightTimeout:
                log.debug("Timed out waiting for selector %s on %s", wait_selector, url)
        await page.wait_for_timeout(delay_ms)
        return await page.content()
    except PlaywrightTimeout:
        log.warning("LinkedIn page timed out: %s", url)
    except Exception:
        log.exception("Could not load LinkedIn page: %s", url)
    return ""


async def crawl_linkedin(keyword: str, location: str, pages: int) -> list[CrawlResult]:
    """Fetch public LinkedIn job-search cards and their public detail pages."""
    results: list[CrawlResult] = []
    search_term = quote(keyword or "Jobs")
    search_location = quote(location or "India")
    log.info("Starting LinkedIn crawl (keyword=%r, location=%r, pages=%d)",
             keyword, location, pages)

    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch(
            headless=True,
            args=["--no-sandbox", "--disable-dev-shm-usage"],
        )
        try:
            for page_number in range(max(1, min(int(pages), 10))):
                context = await _new_context(browser)
                try:
                    page = await context.new_page()
                    search_url = (
                        "https://www.linkedin.com/jobs/search/"
                        f"?keywords={search_term}&location={search_location}"
                        f"&start={page_number * 25}"
                    )
                    html = await _load_page(
                        page, search_url,
                        wait_selector="ul.jobs-search__results-list",
                        delay_ms=3000,
                    )
                    if not html:
                        continue

                    soup = BeautifulSoup(html, "lxml")
                    cards = soup.select("div.base-card, li.jobs-search-results__list-item")
                    for card in cards:
                        link = (
                            card.select_one("a.base-card__full-link")
                            or card.select_one("a[href*='/jobs/view/']")
                        )
                        href = link.get("href", "").split("?")[0] if link else ""
                        if not href.startswith("https://www.linkedin.com/jobs/view/"):
                            continue

                        detail_page = await context.new_page()
                        detail_html = await _load_page(
                            detail_page, href,
                            wait_selector="div.description__text",
                            delay_ms=1800,
                        )
                        await detail_page.close()
                        results.append(CrawlResult(
                            source="LinkedIn",
                            detail_url=href,
                            listing_html=str(card),
                            detail_html=detail_html,
                        ))
                        await asyncio.sleep(random.uniform(1.0, 2.0))
                finally:
                    await context.close()
                await asyncio.sleep(random.uniform(2.0, 4.0))
        finally:
            await browser.close()

    log.info("LinkedIn crawl completed: %d raw listings", len(results))
    return results


async def crawl_all(
    keyword: str = "",
    location: str = "India",
    pages: int = 2,
) -> list[CrawlResult]:
    """Public pipeline entry point; LinkedIn is the only supported source."""
    return await crawl_linkedin(
        keyword=(keyword or "Jobs").strip(),
        location=(location or "India").strip(),
        pages=pages,
    )


if __name__ == "__main__":
    async def _main():
        import json
        results = await crawl_all(keyword="Python Developer", location="India", pages=1)
        with open("crawl_debug.json", "w", encoding="utf-8") as output:
            json.dump(
                [{"source": item.source, "url": item.detail_url,
                  "has_listing_html": bool(item.listing_html),
                  "has_detail_html": bool(item.detail_html)}
                 for item in results],
                output, indent=2,
            )
        log.info("Wrote crawl_debug.json")

    asyncio.run(_main())
