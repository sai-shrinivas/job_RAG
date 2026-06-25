# """crawler.py — Production-grade India job board crawler"""

# import asyncio
# import json
# import logging
# import random
# import time
# from dataclasses import dataclass, field
# from typing import Optional

# import requests
# from bs4 import BeautifulSoup
# from requests.adapters import HTTPAdapter
# from tenacity import (retry, retry_if_exception_type,
#                       stop_after_attempt, wait_exponential)
# from urllib3.util.retry import Retry
# from playwright.async_api import async_playwright, TimeoutError as PWTimeout

# logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  [%(name)s]  %(message)s")
# log = logging.getLogger("crawler")

# CFG = {
#     "request_timeout":    25,
#     "playwright_timeout": 45_000,
#     "min_delay":          1.5,
#     "max_delay":          4.0,
#     "retry_attempts":     3,
#     "backoff_min":        2,
#     "backoff_max":        10,
# }

# PROXIES: list[str] = []

# _UAS = [
#     "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
#     "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
#     "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:126.0) Gecko/20100101 Firefox/126.0",
#     "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
#     "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_5) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Safari/605.1.15"
# ]

# @dataclass
# class CrawlResult:
#     source:       str
#     detail_url:   str
#     listing_html: str
#     detail_html:  str
#     raw_json:     dict = field(default_factory=dict)

# class _RateLimiter:
#     def __init__(self):
#         self._last: dict[str, float] = {}

#     def wait(self, domain: str):
#         now  = time.monotonic()
#         gap  = random.uniform(CFG["min_delay"], CFG["max_delay"])
#         wait = max(0.0, self._last.get(domain, 0) + gap - now)
#         if wait: time.sleep(wait)
#         self._last[domain] = time.monotonic()

# _rl = _RateLimiter()

# def _session(extra_headers: dict = None) -> requests.Session:
#     s = requests.Session()
#     adapter = HTTPAdapter(max_retries=Retry(total=CFG["retry_attempts"], backoff_factor=1.5, status_forcelist={403, 429, 500, 502, 503}))
#     s.mount("http://", adapter)
#     s.mount("https://", adapter)
#     s.headers.update({
#         "User-Agent": random.choice(_UAS),
#         "Accept-Language": "en-US,en;q=0.9",
#         "Connection": "keep-alive",
#         "Upgrade-Insecure-Requests": "1"
#     })
#     if extra_headers: s.headers.update(extra_headers)
#     return s

# @retry(stop=stop_after_attempt(CFG["retry_attempts"]), wait=wait_exponential(min=CFG["backoff_min"], max=CFG["backoff_max"]))
# def _get_html(url: str, sess: requests.Session, params: dict = None) -> str:
#     r = sess.get(url, params=params, timeout=CFG["request_timeout"])
#     if r.status_code == 403: return "" # Avoid hard crashing on bot-blocks
#     r.raise_for_status()
#     return r.text

# @retry(stop=stop_after_attempt(CFG["retry_attempts"]), wait=wait_exponential(min=CFG["backoff_min"], max=CFG["backoff_max"]))
# def _get_json(url: str, sess: requests.Session, params: dict = None) -> dict:
#     r = sess.get(url, params=params, timeout=CFG["request_timeout"])
#     if r.status_code == 403: return {}
#     r.raise_for_status()
#     return r.json()

# def _fetch_detail_html(url: str, sess: requests.Session) -> str:
#     if not url or url == "N/A": return ""
#     try: return _get_html(url, sess) or ""
#     except Exception: return ""

# async def _pw_context(browser):
#     return await browser.new_context(
#         user_agent=random.choice(_UAS),
#         viewport={"width": random.randint(1366, 1920), "height": random.randint(768, 1080)},
#         java_script_enabled=True,
#     )

# async def _pw_goto(page, url: str, wait_sel: str = None, extra_ms: int = 3000) -> str:
#     try:
#         await page.goto(url, wait_until="domcontentloaded", timeout=CFG["playwright_timeout"])
#         await page.add_init_script("""
#             Object.defineProperty(navigator, 'webdriver', {get: () => false});
#             window.chrome = { runtime: {} };
#         """)
#         if wait_sel:
#             try: await page.wait_for_selector(wait_sel, timeout=10_000)
#             except PWTimeout: pass
#         await page.wait_for_timeout(extra_ms)
#         return await page.content()
#     except Exception as e:
#         log.debug("PW error %s: %s", url, e)
#         return ""

# # ---- Crawlers ----

# def crawl_naukri(keyword: str, location: str, pages: int) -> list[CrawlResult]:
#     results = []
#     sess = _session({"appid": "109", "systemid": "109"})
#     for pg in range(1, pages + 1):
#         _rl.wait("naukri.com")
#         data = _get_json("https://www.naukri.com/jobapi/v3/search", sess, {
#             "noOfResults": 20, "urlType": "search_by_keyword", "searchType": "adv",
#             "keyword": keyword, "location": location, "pageNo": pg, "src": "jobsearchDesk"
#         }) or {}
#         for job in data.get("jobDetails", []):
#             url = job.get("jdURL", "N/A")
#             results.append(CrawlResult("Naukri", url, "", _fetch_detail_html(url, _session()), job))
#     return results

# def crawl_indeed(keyword: str, location: str, pages: int) -> list[CrawlResult]:
#     results = []
#     sess = _session()
#     for pg in range(pages):
#         _rl.wait("in.indeed.com")
#         html = _get_html("https://in.indeed.com/jobs", sess, {"q": keyword, "l": location, "start": pg * 10}) or ""
#         soup = BeautifulSoup(html, "lxml")
        
#         # New Fallback for Indeed: Look for standard cards if script extraction fails
#         for card in soup.select("div.job_seen_beacon, td.resultContent"):
#             link = card.select_one("h2.jobTitle a, a[data-jk], a.jcs-JobTitle")
#             if not link: continue
#             jk = link.get("data-jk")
#             if not jk:
#                 href = link.get("href", "")
#                 if "jk=" in href: jk = href.split("jk=")[1].split("&")[0]
            
#             d_url = f"https://in.indeed.com/viewjob?jk={jk}" if jk else "N/A"
#             if d_url != "N/A":
#                 results.append(CrawlResult("Indeed", d_url, str(card), _fetch_detail_html(d_url, _session())))
#     return results

# async def crawl_linkedin(keyword: str, location: str, pages: int) -> list[CrawlResult]:
#     results = []
#     async with async_playwright() as p:
#         browser = await p.chromium.launch(headless=True, args=["--no-sandbox", "--disable-blink-features=AutomationControlled"])
#         for pg in range(pages):
#             ctx = await _pw_context(browser)
#             page = await ctx.new_page()
#             url = f"https://www.linkedin.com/jobs/search/?keywords={keyword}&location={location}&start={pg * 25}"
#             html = await _pw_goto(page, url, wait_sel="ul.jobs-search__results-list")
            
#             if html:
#                 soup = BeautifulSoup(html, "lxml")
#                 cards = soup.select("div.base-card, li.jobs-search-results__list-item, div.job-search-card")
#                 for card in cards:
#                     link = card.select_one("a.base-card__full-link, a.hidden-nested-link")
#                     href = link.get("href", "").split("?")[0] if link else "N/A"
#                     if href != "N/A":
#                         det_page = await ctx.new_page()
#                         det_html = await _pw_goto(det_page, href, wait_sel="div.description__text", extra_ms=1500)
#                         await det_page.close()
#                         results.append(CrawlResult("LinkedIn", href, str(card), det_html))
#             await ctx.close()
#         await browser.close()
#     return results

# # Wrapper
# async def crawl_all(keyword: str = "", location: str = "India", pages: int = 2) -> list[CrawlResult]:
#     results = []
#     # Add synchronous
#     for fn in [crawl_naukri, crawl_indeed]:
#         try: results += fn(keyword, location, pages)
#         except Exception as e: log.error(f"{fn.__name__} failed: {e}")
#     # Add asynchronous
#     try: results += await crawl_linkedin(keyword, location, pages)
#     except Exception as e: log.error(f"LinkedIn failed: {e}")
    
#     log.info("Total fetched: %d", len(results))
#     return results

"""
crawler.py — Production-grade India job board crawler
======================================================

Strategy per site:
  Naukri      → Internal JSON API  (most stable)
  Foundit     → Internal JSON API
  Indeed      → Internal JSON API  (embedded in page script)
  TimesJobs   → HTTP + BS4
  Internshala → HTTP + BS4
  Shine       → HTTP + BS4
  Hirist      → HTTP + BS4
  LinkedIn    → Playwright stealth
  Glassdoor   → Playwright stealth
  Wellfound   → Playwright stealth

Production features:
  ✔ API-first (JSON APIs rarely restructure)
  ✔ Per-domain rate limiting
  ✔ Retry with exponential back-off + jitter (tenacity)
  ✔ 20-UA rotating pool
  ✔ Optional proxy rotation  (fill PROXIES list below)
  ✔ Playwright anti-detection flags
  ✔ Graceful degradation — one site failing never stops others
  ✔ Detail-page fetching
"""

import asyncio
import json
import logging
import random
import time
from dataclasses import dataclass, field
from typing import Optional
from urllib.parse import urlencode

import requests
from bs4 import BeautifulSoup
from requests.adapters import HTTPAdapter
from tenacity import (retry, retry_if_exception_type,
                      stop_after_attempt, wait_exponential)
from urllib3.util.retry import Retry
from playwright.async_api import async_playwright, TimeoutError as PWTimeout

# ── Logging ───────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  [%(name)s]  %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger("crawler")

# ── User-editable config ──────────────────────────────────────────────────────
CFG = {
    "request_timeout":    22,
    "playwright_timeout": 38_000,
    "min_delay":          1.4,
    "max_delay":          3.8,
    "retry_attempts":     4,
    "backoff_min":        2,
    "backoff_max":        16,
}

# Drop residential / datacenter proxy strings here:
#   "http://user:pass@1.2.3.4:8080"
PROXIES: list[str] = []

# ── UA pool — 20 real desktop / mobile agents ─────────────────────────────────
_UAS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Safari/605.1.15",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:125.0) Gecko/20100101 Firefox/125.0",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:124.0) Gecko/20100101 Firefox/124.0",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36 Edg/124.0.0.0",
    "Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:125.0) Gecko/20100101 Firefox/125.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_4) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 OPR/106.0.0.0",
    "Mozilla/5.0 (Linux; Android 14; Pixel 8 Pro) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_4 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4 Mobile/15E148 Safari/604.1",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:125.0) Gecko/20100101 Firefox/125.0",
    "Mozilla/5.0 (X11; Linux x86_64; rv:124.0) Gecko/20100101 Firefox/124.0",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/117.0.0.0 Safari/537.36",
]


# ── Shared data contract ──────────────────────────────────────────────────────
@dataclass
class CrawlResult:
    source:       str
    detail_url:   str
    listing_html: str
    detail_html:  str
    raw_json:     dict = field(default_factory=dict)


# ── Rate limiter ──────────────────────────────────────────────────────────────
class _RateLimiter:
    def __init__(self):
        self._last: dict[str, float] = {}

    def wait(self, domain: str):
        now  = time.monotonic()
        gap  = random.uniform(CFG["min_delay"], CFG["max_delay"])
        wait = max(0.0, self._last.get(domain, 0) + gap - now)
        if wait:
            time.sleep(wait)
        self._last[domain] = time.monotonic()


_rl = _RateLimiter()


# ── HTTP session factory ──────────────────────────────────────────────────────
def _session(extra_headers: dict = None) -> requests.Session:
    s = requests.Session()
    urllib3_retry = Retry(
        total=CFG["retry_attempts"],
        backoff_factor=1.5,
        status_forcelist={429, 500, 502, 503, 504},
        allowed_methods={"GET", "POST"},
        raise_on_status=False,
    )
    adapter = HTTPAdapter(max_retries=urllib3_retry)
    s.mount("http://",  adapter)
    s.mount("https://", adapter)
    s.headers.update({
        "User-Agent":      random.choice(_UAS),
        "Accept-Language": "en-IN,en;q=0.9",
        "Accept-Encoding": "gzip, deflate, br",
        "Connection":      "keep-alive",
    })
    if extra_headers:
        s.headers.update(extra_headers)
    if PROXIES:
        p = random.choice(PROXIES)
        s.proxies = {"http": p, "https": p}
    return s


# ── Tenacity-wrapped fetchers ─────────────────────────────────────────────────
@retry(
    stop=stop_after_attempt(CFG["retry_attempts"]),
    wait=wait_exponential(min=CFG["backoff_min"], max=CFG["backoff_max"]),
    retry=retry_if_exception_type((requests.RequestException, ValueError)),
    reraise=False,
)
def _get_html(url: str, sess: requests.Session, params: dict = None) -> str:
    r = sess.get(url, params=params, timeout=CFG["request_timeout"])
    r.raise_for_status()
    return r.text


@retry(
    stop=stop_after_attempt(CFG["retry_attempts"]),
    wait=wait_exponential(min=CFG["backoff_min"], max=CFG["backoff_max"]),
    retry=retry_if_exception_type((requests.RequestException, ValueError)),
    reraise=False,
)
def _get_json(url: str, sess: requests.Session, params: dict = None) -> dict:
    r = sess.get(url, params=params, timeout=CFG["request_timeout"])
    r.raise_for_status()
    return r.json()


def _fetch_detail_html(url: str, sess: requests.Session) -> str:
    if not url or url == "N/A":
        return ""
    try:
        return _get_html(url, sess) or ""
    except Exception as e:
        log.debug("detail fetch failed %s: %s", url, e)
        return ""


# ── Playwright stealth context ────────────────────────────────────────────────
async def _pw_context(browser):
    return await browser.new_context(
        user_agent=random.choice(_UAS),
        locale="en-IN",
        timezone_id="Asia/Kolkata",
        viewport={"width": random.randint(1280, 1440), "height": random.randint(700, 900)},
        extra_http_headers={
            "Accept-Language": "en-IN,en;q=0.9",
            "Accept":          "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        },
        java_script_enabled=True,
    )


async def _pw_goto(page, url: str, wait_sel: str = None, extra_ms: int = 2800) -> str:
    try:
        await page.goto(url, wait_until="domcontentloaded", timeout=CFG["playwright_timeout"])
        await page.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
            Object.defineProperty(navigator, 'plugins',   {get: () => [1,2,3]});
            Object.defineProperty(navigator, 'languages', {get: () => ['en-IN','en']});
        """)
        if wait_sel:
            try:
                await page.wait_for_selector(wait_sel, timeout=9_000)
            except PWTimeout:
                pass
        await page.wait_for_timeout(extra_ms)
        return await page.content()
    except PWTimeout:
        log.warning("Playwright timeout: %s", url)
        return ""
    except Exception as e:
        log.error("Playwright error %s: %s", url, e)
        return ""


# ═══════════════════════════════════════════════════════════════════════════════
#  SITE CRAWLERS
# ═══════════════════════════════════════════════════════════════════════════════

# ── 1. Naukri — Internal JSON API ─────────────────────────────────────────────
# def crawl_naukri(keyword: str, location: str, pages: int) -> list[CrawlResult]:
#     results = []
#     log.info("[Naukri] API crawl starting (keyword=%r, pages=%d)", keyword, pages)
#     sess = _session(extra_headers={
#         "appid":    "109",
#         "systemid": "109",
#         "Accept":   "application/json",
#         "Referer":  "https://www.naukri.com/",
#     })
#     for pg in range(1, pages + 1):
#         _rl.wait("naukri.com")
#         data = _get_json("https://www.naukri.com/jobapi/v3/search", sess, {
#             "noOfResults": 20,
#             "urlType":     "search_by_keyword",
#             "searchType":  "adv",
#             "keyword":     keyword,
#             "location":    location,
#             "pageNo":      pg,
#             "src":         "jobsearchDesk",
#         }) or {}
#         jobs = data.get("jobDetails", [])
#         if not jobs:
#             log.warning("[Naukri] Empty page %d — stopping early", pg)
#             break
#         for job in jobs:
#             detail_url  = job.get("jdURL", "N/A")
#             _rl.wait("naukri.com")
#             detail_html = _fetch_detail_html(detail_url, _session()) if detail_url != "N/A" else ""
#             results.append(CrawlResult(
#                 source="Naukri", detail_url=detail_url,
#                 listing_html="", detail_html=detail_html, raw_json=job,
#             ))
#     log.info("[Naukri] → %d records", len(results))
#     return results


# # ── 2. Foundit — Internal JSON API ────────────────────────────────────────────
# def crawl_foundit(keyword: str, location: str, pages: int) -> list[CrawlResult]:
#     results = []
#     log.info("[Foundit] API crawl starting")
#     sess = _session(extra_headers={
#         "Accept":  "application/json",
#         "Referer": "https://www.foundit.in/",
#         "Origin":  "https://www.foundit.in",
#     })
#     for pg in range(1, pages + 1):
#         _rl.wait("foundit.in")
#         data = _get_json("https://www.foundit.in/middleware/jobsearch/v1/search", sess, {
#             "query":        keyword,
#             "locationCode": location,
#             "pageNo":       pg,
#             "pageSize":     20,
#             "sort":         "1",
#         }) or {}
#         jobs = data.get("jobSearchResponse", {}).get("data", {}).get("jobs", [])
#         if not jobs:
#             log.warning("[Foundit] Empty page %d — stopping early", pg)
#             break
#         for job in jobs:
#             detail_url  = "https://www.foundit.in" + job.get("applyLink", "")
#             _rl.wait("foundit.in")
#             detail_html = _fetch_detail_html(detail_url, _session())
#             results.append(CrawlResult(
#                 source="Foundit", detail_url=detail_url,
#                 listing_html="", detail_html=detail_html, raw_json=job,
#             ))
#     log.info("[Foundit] → %d records", len(results))
#     return results


# # ── 3. Indeed India — embedded JSON ───────────────────────────────────────────
# def crawl_indeed(keyword: str, location: str, pages: int) -> list[CrawlResult]:
#     results = []
#     log.info("[Indeed] crawl starting")
#     sess = _session(extra_headers={
#         "Accept":  "application/json, text/plain, */*",
#         "Referer": "https://in.indeed.com/",
#         "Host":    "in.indeed.com",
#     })
#     for pg in range(pages):
#         _rl.wait("in.indeed.com")
#         html = _get_html("https://in.indeed.com/jobs", sess,
#                          {"q": keyword, "l": location, "start": pg * 15, "limit": 15}) or ""
#         if not html:
#             continue
#         soup = BeautifulSoup(html, "lxml")
#         parsed = False
#         for script in soup.find_all("script"):
#             if script.string and "jobKeysWithInfo" in (script.string or ""):
#                 try:
#                     raw    = script.string
#                     start  = raw.index("window.mosaic.providerData")
#                     end    = raw.index("};", start) + 2
#                     blob   = raw[start:end].split("=", 1)[1].strip().rstrip(";")
#                     mosaic = json.loads(blob)
#                     tiles  = (mosaic
#                                .get("mosaic-provider-jobcards", {})
#                                .get("metaData", {})
#                                .get("mosaicProviderJobCardsModel", {})
#                                .get("tiles", []))
#                     for tile in tiles:
#                         jk      = tile.get("jobkey", "")
#                         d_url   = f"https://in.indeed.com/viewjob?jk={jk}" if jk else "N/A"
#                         _rl.wait("in.indeed.com")
#                         det_html = _fetch_detail_html(d_url, _session())
#                         results.append(CrawlResult(
#                             source="Indeed", detail_url=d_url,
#                             listing_html=str(tile), detail_html=det_html, raw_json=tile,
#                         ))
#                     parsed = True
#                 except Exception:
#                     pass
#         # HTML fallback if JSON extraction fails
#         if not parsed:
#             for card in soup.select("div.job_seen_beacon, div.jobsearch-ResultsList > li"):
#                 link  = card.select_one("h2.jobTitle a, a[data-jk]")
#                 jk    = link.get("data-jk", "") if link else ""
#                 d_url = f"https://in.indeed.com/viewjob?jk={jk}" if jk else "N/A"
#                 _rl.wait("in.indeed.com")
#                 det_html = _fetch_detail_html(d_url, _session())
#                 results.append(CrawlResult(
#                     source="Indeed", detail_url=d_url,
#                     listing_html=str(card), detail_html=det_html,
#                 ))
#     log.info("[Indeed] → %d records", len(results))
#     return results


# # ── 4. Internshala — HTTP + BS4 ───────────────────────────────────────────────
# def crawl_internshala(keyword: str, pages: int) -> list[CrawlResult]:
#     results = []
#     log.info("[Internshala] crawling")
#     sess = _session()
#     slug = keyword.replace(" ", "-").lower()
#     for pg in range(1, pages + 1):
#         _rl.wait("internshala.com")
#         html = _get_html(f"https://internshala.com/jobs/{slug}-jobs/page-{pg}/", sess) or ""
#         if not html:
#             continue
#         soup = BeautifulSoup(html, "lxml")
#         for card in soup.select("div.individual_internship, div.internship-card, div.internship_meta"):
#             link  = (card.select_one("h3.job-internship-name a") or
#                      card.select_one("a.job-title-href") or
#                      card.select_one("h3 a"))
#             href  = link.get("href", "") if link else ""
#             d_url = ("https://internshala.com" + href) if href.startswith("/") else href or "N/A"
#             _rl.wait("internshala.com")
#             det_html = _fetch_detail_html(d_url, _session())
#             results.append(CrawlResult(
#                 source="Internshala", detail_url=d_url,
#                 listing_html=str(card), detail_html=det_html,
#             ))
#     log.info("[Internshala] → %d records", len(results))
#     return results


# # ── 5. TimesJobs — HTTP + BS4 ─────────────────────────────────────────────────
# def crawl_timesjobs(keyword: str, pages: int) -> list[CrawlResult]:
#     results = []
#     log.info("[TimesJobs] crawling")
#     sess = _session()
#     for pg in range(1, pages + 1):
#         _rl.wait("timesjobs.com")
#         html = _get_html("https://www.timesjobs.com/candidate/job-search.html", sess, {
#             "searchType": "personalizedSearch", "from": "submit",
#             "txtKeywords": keyword, "txtLocation": "India",
#             "sequence": pg, "startPage": pg,
#         }) or ""
#         if not html:
#             continue
#         soup = BeautifulSoup(html, "lxml")
#         for card in soup.select("li.clearfix.job-bx, div.job-container"):
#             link  = card.select_one("h2 a, h3 a, a.position")
#             href  = link.get("href", "") if link else ""
#             d_url = href if href.startswith("http") else "N/A"
#             _rl.wait("timesjobs.com")
#             det_html = _fetch_detail_html(d_url, _session())
#             results.append(CrawlResult(
#                 source="TimesJobs", detail_url=d_url,
#                 listing_html=str(card), detail_html=det_html,
#             ))
#     log.info("[TimesJobs] → %d records", len(results))
#     return results


# # ── 6. Shine — HTTP + BS4 ─────────────────────────────────────────────────────
# def crawl_shine(keyword: str, pages: int) -> list[CrawlResult]:
#     results = []
#     log.info("[Shine] crawling")
#     sess = _session(extra_headers={"Referer": "https://www.shine.com/"})
#     slug = keyword.replace(" ", "-").lower()
#     for pg in range(1, pages + 1):
#         _rl.wait("shine.com")
#         html = _get_html(f"https://www.shine.com/job-search/{slug}-jobs/", sess, {"page": pg}) or ""
#         if not html:
#             continue
#         soup  = BeautifulSoup(html, "lxml")
#         cards = (soup.select("div.jobCard") or
#                  soup.select("div[class*='job-card']") or
#                  soup.select("li[class*='job']"))
#         for card in cards:
#             link = (card.select_one("h3 a") or
#                     card.select_one("h2 a") or
#                     card.select_one("a[href*='/job-detail']"))
#             href = link.get("href", "") if link else ""
#             if href.startswith("/"):
#                 href = "https://www.shine.com" + href
#             d_url = href or "N/A"
#             _rl.wait("shine.com")
#             det_html = _fetch_detail_html(d_url, _session())
#             results.append(CrawlResult(
#                 source="Shine", detail_url=d_url,
#                 listing_html=str(card), detail_html=det_html,
#             ))
#     log.info("[Shine] → %d records", len(results))
#     return results


# # ── 7. Hirist — HTTP + BS4 ────────────────────────────────────────────────────
# def crawl_hirist(keyword: str, pages: int) -> list[CrawlResult]:
#     results = []
#     log.info("[Hirist] crawling")
#     sess = _session()
#     slug = keyword.replace(" ", "-").lower()
#     for pg in range(1, pages + 1):
#         _rl.wait("hirist.tech")
#         html = _get_html(f"https://www.hirist.tech/search/{slug}/?page={pg}", sess) or ""
#         if not html:
#             continue
#         soup = BeautifulSoup(html, "lxml")
#         for card in (soup.select("div.job-card") or soup.select("div[class*='jobCard']")):
#             link  = (card.select_one("h2.job-title a") or
#                      card.select_one("h3 a") or
#                      card.select_one("a[href*='/j/']"))
#             href  = link.get("href", "") if link else ""
#             d_url = href if href.startswith("http") else (
#                 "https://www.hirist.tech" + href) if href else "N/A"
#             _rl.wait("hirist.tech")
#             det_html = _fetch_detail_html(d_url, _session())
#             results.append(CrawlResult(
#                 source="Hirist", detail_url=d_url,
#                 listing_html=str(card), detail_html=det_html,
#             ))
#     log.info("[Hirist] → %d records", len(results))
#     return results


# ── 8. LinkedIn — Playwright stealth ──────────────────────────────────────────
async def crawl_linkedin(keyword: str, location: str, pages: int) -> list[CrawlResult]:
    results = []
    log.info("[LinkedIn] Playwright crawl starting")
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=True,
            args=[
                "--no-sandbox", "--disable-blink-features=AutomationControlled",
                "--disable-infobars", "--disable-extensions",
                "--disable-dev-shm-usage", "--disable-gpu",
            ],
        )
        for pg in range(pages):
            ctx  = await _pw_context(browser)
            page = await ctx.new_page()
            url  = (
                f"https://www.linkedin.com/jobs/search/"
                f"?keywords={keyword.replace(' ', '%20')}"
                f"&location={location}&start={pg * 25}&f_TPR=r604800"
            )
            html = await _pw_goto(page, url, wait_sel="ul.jobs-search__results-list", extra_ms=3500)
            if html:
                soup  = BeautifulSoup(html, "lxml")
                cards = (soup.select("div.base-card") or
                         soup.select("li.jobs-search-results__list-item"))
                for card in cards:
                    link     = (card.select_one("a.base-card__full-link") or
                                card.select_one("a[href*='/jobs/view/']"))
                    href     = link.get("href", "").split("?")[0] if link else "N/A"
                    det_html = ""
                    if href != "N/A":
                        det_page = await ctx.new_page()
                        det_html = await _pw_goto(det_page, href,
                                                  wait_sel="div.description__text", extra_ms=2000)
                        await det_page.close()
                        await asyncio.sleep(random.uniform(1.5, 3))
                    results.append(CrawlResult(
                        source="LinkedIn", detail_url=href,
                        listing_html=str(card), detail_html=det_html,
                    ))
            await ctx.close()
            await asyncio.sleep(random.uniform(3, 6))
        await browser.close()
    log.info("[LinkedIn] → %d records", len(results))
    return results


# ── 9. Glassdoor — Playwright stealth ─────────────────────────────────────────
# async def crawl_glassdoor(keyword: str, location: str, pages: int) -> list[CrawlResult]:
#     results = []
#     log.info("[Glassdoor] Playwright crawl starting")
#     async with async_playwright() as p:
#         browser = await p.chromium.launch(
#             headless=True,
#             args=["--no-sandbox", "--disable-blink-features=AutomationControlled"],
#         )
#         ctx  = await _pw_context(browser)
#         page = await ctx.new_page()
#         for pg in range(1, pages + 1):
#             url  = (
#                 f"https://www.glassdoor.co.in/Job/india-{keyword.replace(' ', '-')}"
#                 f"-jobs-SRCH_IL.0,5_IN115_KO6,{6 + len(keyword)}.htm?p={pg}"
#             )
#             html = await _pw_goto(page, url, extra_ms=4000)
#             # Dismiss cookie / login modal
#             for sel in ["button[data-test='modal-close-btn']", "button.modal_closeIcon",
#                         "span.SVGInline.modal_closeIcon"]:
#                 try:
#                     btn = page.locator(sel).first
#                     if await btn.is_visible(timeout=3000):
#                         await btn.click()
#                         await page.wait_for_timeout(800)
#                         html = await page.content()
#                         break
#                 except Exception:
#                     pass
#             if not html:
#                 continue
#             soup  = BeautifulSoup(html, "lxml")
#             cards = (soup.select("li.react-job-listing") or
#                      soup.select("li[data-test='jobListing']") or
#                      soup.select("div[data-test='job-listing']"))
#             for card in cards:
#                 link = (card.select_one("a.jobLink") or
#                         card.select_one("a[data-test='job-link']") or
#                         card.select_one("a[href*='/job-listing/']"))
#                 href = link.get("href", "") if link else ""
#                 if href.startswith("/"):
#                     href = "https://www.glassdoor.co.in" + href
#                 d_url    = href or "N/A"
#                 det_html = ""
#                 if d_url != "N/A":
#                     det_page = await ctx.new_page()
#                     det_html = await _pw_goto(det_page, d_url,
#                                               wait_sel="div.jobDescriptionContent", extra_ms=2500)
#                     await det_page.close()
#                     await asyncio.sleep(random.uniform(2, 4))
#                 results.append(CrawlResult(
#                     source="Glassdoor", detail_url=d_url,
#                     listing_html=str(card), detail_html=det_html,
#                 ))
#             await asyncio.sleep(random.uniform(3, 5))
#         await ctx.close()
#         await browser.close()
#     log.info("[Glassdoor] → %d records", len(results))
#     return results


# # ── 10. Wellfound — Playwright stealth ────────────────────────────────────────
# async def crawl_wellfound(keyword: str, pages: int) -> list[CrawlResult]:
#     results = []
#     log.info("[Wellfound] Playwright crawl starting")
#     async with async_playwright() as p:
#         browser = await p.chromium.launch(
#             headless=True,
#             args=["--no-sandbox", "--disable-blink-features=AutomationControlled"],
#         )
#         ctx  = await _pw_context(browser)
#         page = await ctx.new_page()
#         await _pw_goto(page, f"https://wellfound.com/jobs?q={keyword.replace(' ', '+')}&l=India",
#                        extra_ms=5000)
#         for _ in range(pages):
#             await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
#             await page.wait_for_timeout(2500)
#         html = await page.content()
#         if html:
#             soup  = BeautifulSoup(html, "lxml")
#             cards = (soup.select("div[data-test='StartupResult']") or
#                      soup.select("div.styles_component__Ey28k") or
#                      soup.select("div[class*='JobListings']"))
#             for card in cards:
#                 link = (card.select_one("a[data-test='job-link']") or
#                         card.select_one("a.font-semibold") or
#                         card.select_one("a[href*='/jobs/']"))
#                 href = link.get("href", "") if link else ""
#                 if href and not href.startswith("http"):
#                     href = "https://wellfound.com" + href
#                 d_url    = href or "N/A"
#                 det_html = ""
#                 if d_url != "N/A":
#                     det_page = await ctx.new_page()
#                     det_html = await _pw_goto(det_page, d_url,
#                                               wait_sel="div.jobDescription", extra_ms=2000)
#                     await det_page.close()
#                     await asyncio.sleep(random.uniform(1.5, 3))
#                 results.append(CrawlResult(
#                     source="Wellfound", detail_url=d_url,
#                     listing_html=str(card), detail_html=det_html,
#                 ))
#         await ctx.close()
#         await browser.close()
#     log.info("[Wellfound] → %d records", len(results))
#     return results


# ═══════════════════════════════════════════════════════════════════════════════
#  PUBLIC API
# ═══════════════════════════════════════════════════════════════════════════════

async def crawl_all(
    keyword:  str = "",
    location: str = "India",
    pages:    int = 2,
) -> list[CrawlResult]:
    """
    Run all site crawlers and return a flat list of CrawlResult objects.
    Pass this list directly to scraper.scrape_all().

    Parameters
    ----------
    keyword  : job search term
    location : city or 'India' for nationwide
    pages    : pages per site (1 page ≈ 15–20 jobs)
    """
    all_results: list[CrawlResult] = []

     # API / HTTP sites (synchronous)
    if not keyword:
        keyword=" "
    # for fn, kwargs in [
    #     (crawl_naukri,      dict(keyword=keyword, location=location, pages=pages)),
    #     (crawl_foundit,     dict(keyword=keyword, location=location, pages=pages)),
    #     (crawl_indeed,      dict(keyword=keyword, location=location, pages=pages)),
    #     (crawl_internshala, dict(keyword=keyword.split()[0],         pages=pages)),
    #     (crawl_timesjobs,   dict(keyword=keyword,                    pages=pages)),
    #     (crawl_shine,       dict(keyword=keyword,                    pages=pages)),
    #     (crawl_hirist,      dict(keyword=keyword.split()[0],         pages=pages)),
    # ]:
    #     try:
    #         all_results += fn(**kwargs)
    #     except Exception as e:
    #         log.error("[%s] crawl failed: %s", fn.__name__, e)

    # Playwright sites (async)
    for coro in [
        crawl_linkedin(keyword, location, pages),
        # crawl_glassdoor(keyword, location, pages),
        # crawl_wellfound(keyword.split()[0], pages),
    ]:
        try:
            all_results += await coro
        except Exception as e:
            log.error("Playwright crawl failed: %s", e)

    log.info("===== Total raw records: %d =====", len(all_results))
    return all_results


# ── CLI (debug / standalone) ──────────────────────────────────────────────────
if __name__ == "__main__":
    async def _main():
        results = await crawl_all(keyword="", location="India", pages=1)
        with open("crawl_debug.json", "w", encoding="utf-8") as f:
            json.dump(
                [{"source": r.source, "url": r.detail_url,
                  "has_json": bool(r.raw_json),
                  "listing_snippet": r.listing_html[:120],
                  "detail_snippet":  r.detail_html[:120]}
                 for r in results],
                f, indent=2, ensure_ascii=False,
            )
        log.info("Wrote crawl_debug.json")

    asyncio.run(_main())