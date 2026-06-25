# # """scraper.py — Production-grade parser for India job boards"""

# # import logging
# # import re
# # from dataclasses import asdict, dataclass
# # from datetime import date, datetime, timedelta
# # from typing import Optional
# # from bs4 import BeautifulSoup, Tag
# # from Text_embedding import get_embedding

# # log = logging.getLogger("scraper")

# # @dataclass
# # class _Job:
# #     title: str; company: str; location: str; url: str; description: str
# #     skills: list; posted_at: str; experience: str; work_type: str
# #     work_mode: str; source: str

# # def _t(el: Optional[Tag], default: str = "N/A") -> str:
# #     return el.get_text(" ", strip=True) if el else default

# # class MultiSelector:
# #     def __init__(self, soup: BeautifulSoup): self.soup = soup
# #     def text(self, *selectors: str, default: str = "N/A") -> str:
# #         for sel in selectors:
# #             if el := self.soup.select_one(sel): return el.get_text(" ", strip=True)
# #         return default

# # class LabelExtractor:
# #     _PATTERNS = {
# #         "experience": [r"(\d+[\s-]+(?:to[\s-]+)?\d*\+?\s*years?)", r"exp[:\s]+([^\n]{3,30})"],
# #         "work_type": [r"\b(full[\s-]?time|part[\s-]?time|contract|internship|freelance)\b"],
# #         "work_mode": [r"\b(remote|hybrid|on[\s-]?site|work from home|wfh)\b"],
# #         "posted_at": [r"(\d+\s+(?:day|hour|week|month)s?\s+ago)"]
# #     }
# #     def __init__(self, text: str): self._t = text.lower(); self._raw = text
# #     def get(self, key: str, default: str = "N/A") -> str:
# #         for pat in self._PATTERNS.get(key, []):
# #             if m := re.search(pat, self._t, re.IGNORECASE):
# #                 val = m.group(1).strip()
# #                 return self._raw[m.start(1):m.start(1)+len(val)].strip()
# #         return default

# # def extract_skills(text: str) -> list[str]:
# #     vocab = ["python","java","javascript","react","angular","node.js","sql","aws","docker","linux","machine learning"]
# #     if not text: return []
# #     return [s.title() for s in vocab if re.search(r"(?<![a-z0-9\-])" + re.escape(s) + r"(?![a-z0-9\-])", text, re.IGNORECASE)]

# # # --- Parsers ---

# # def _parse_indeed(r) -> Optional[_Job]:
# #     card = BeautifulSoup(r.listing_html, "lxml")
# #     det  = BeautifulSoup(r.detail_html, "lxml") if r.detail_html else None
# #     ms_c, ms_d = MultiSelector(card), MultiSelector(det) if det else None
    
# #     title = ms_c.text("h2.jobTitle", "a.jcs-JobTitle", "span[title]")
# #     company = ms_c.text("span.companyName", "span[data-testid='company-name']")
# #     location = ms_c.text("div.companyLocation", "div[data-testid='text-location']")
    
# #     raw_desc = ms_d.text("div#jobDescriptionText", "div.jobsearch-jobDescriptionText") if ms_d else "N/A"
# #     return _Job(
# #         title=title, company=company, location=location, url=r.detail_url,
# #         description=raw_desc, skills=extract_skills(raw_desc), posted_at="N/A",
# #         experience="N/A", work_type="Full-time", work_mode="On-site", source="Indeed"
# #     )

# # def _parse_linkedin(r) -> Optional[_Job]:
# #     card = BeautifulSoup(r.listing_html, "lxml")
# #     det  = BeautifulSoup(r.detail_html, "lxml") if r.detail_html else None
# #     ms_c, ms_d = MultiSelector(card), MultiSelector(det) if det else None
    
# #     title = ms_c.text("h3.base-search-card__title", "span.sr-only")
# #     company = ms_c.text("h4.base-search-card__subtitle", "a.hidden-nested-link")
# #     location = ms_c.text("span.job-search-card__location")
    
# #     raw_desc = ms_d.text("div.description__text", "div.show-more-less-html__markup") if ms_d else "N/A"
# #     return _Job(
# #         title=title, company=company, location=location, url=r.detail_url,
# #         description=raw_desc, skills=extract_skills(raw_desc), posted_at="N/A",
# #         experience="N/A", work_type="Full-time", work_mode="On-site", source="LinkedIn"
# #     )

# # _PARSERS = { "Indeed": _parse_indeed, "LinkedIn": _parse_linkedin }

# # def scrape_all(crawl_results, model) -> list[dict]:
# #     jobs = []
# #     for r in crawl_results:
# #         parser = _PARSERS.get(r.source)
# #         if not parser: continue
# #         try:
# #             job = parser(r)
# #             if job and job.title != "N/A":
# #                 jobs.append({
# #                     "title": job.title, "company": job.company, "location": job.location,
# #                     "url": job.url, "posted_at": date.today(), "experience": job.experience,
# #                     "type": job.work_type, "embedding": get_embedding(job.title + " " + job.description, model),
# #                     "description": job.description, "skills": job.skills,
# #                 })
# #         except Exception as e: log.error(f"Parse error: {e}")
# #     return jobs

# # To scrape data from websites

# # from bs4 import BeautifulSoup
# # from  playwright.sync_api import sync_playwright
# # import requests

# #  with sync_playwright() as p:
# #      browser=p.chromium.launch(headless=False)
# #      page=browser.new_page()
# #      page.goto("https://www.linkedin.com/jobs/search?location=India&geoId=102713980&currentJobId=4423368682&position=1&pageNum=0")

# # url=f"https://www.linkedin.com/jobs/search?location=India&geoId=102713980&currentJobId=4423368682&position=1&pageNum=0"*/
   
# #     page.wait_for_selector(".base-search-card__title")
# #     titles=page.query_selector_all(".base-search-card__title")
# #     for title in titles:
# #         if title := 'JSHandle@node':
# #             page.wait_for_selector(".base-search-card__title")
# #             titles=page.query_selector_all(".base-search-card__title")
# #             print(title)
# #             print('\n')

# # title_list=[]
# # page =0
# # while page<10:
# #     url=f"https://www.linkedin.com/jobs/search?location=India&geoId=102713980&currentJobId=4423368682&position=1&pageNum={page}"
# #     content= requests.get(url).text
# #     soup= BeautifulSoup(content,'lxml')
# #     titles=soup.find_all("h3", class_="base-search-card__title")
# #     for title in titles:
# #         if title not in title_list:
# #             title_list.append(title.text)
# #     page+=1
# """
# scraper.py — Production-grade parser for India job boards
# ==========================================================

# DB Schema (public."Jobs"):
#   title       str
#   company     str
#   location    str        default 'Worldwide'
#   url         str
#   description str        ← includes Work Mode and Source appended as metadata
#   skills      list[str]
#   posted_at   DATE
#   experience  str
#   type        str        ← normalised work type  (Full-time | Part-time | Contract | Internship | Freelance)
#   embedding   vector(384)

# Fields work_mode and source are folded into description as a footer block.
# Call scrape_all(crawl_results) → list[dict] ready for Database.insert_job().
# """

# import logging
# import re
# from dataclasses import asdict, dataclass, field
# from datetime import date, datetime, timedelta
# from typing import Optional

# from bs4 import BeautifulSoup, Tag
# from Text_embedding import get_embedding

# log = logging.getLogger("scraper")

# # # ── Embedding model (loaded once at import time) ──────────────────────────────
# # try:
# #     from sentence_transformers import SentenceTransformer as _ST
# #     _EMBED_MODEL = _ST("all-MiniLM-L6-v2")   # produces 384-dim vectors
# #     _HAS_EMBED   = True
# # except ImportError:
# #     log.warning("sentence-transformers not installed — embeddings will be zero vectors")
# #     _HAS_EMBED   = False
# #     _EMBED_MODEL = None


# # def _embed(text: str) -> str:
# #     """Return a pgvector-compatible string '[x,x,…]' of 384 floats."""
# #     if _HAS_EMBED and text:
# #         vec = _EMBED_MODEL.encode(text[:512], normalize_embeddings=True).tolist()
# #     else:
# #         vec = [0.0] * 384
# #     return "[" + ",".join(f"{v:.6f}" for v in vec) + "]"


# # ═══════════════════════════════════════════════════════════════════════════════
# #  INTERNAL JOB DATACLASS  (work_mode + source kept only for building description)
# # ═══════════════════════════════════════════════════════════════════════════════

# @dataclass
# class _Job:
#     title:       str
#     company:     str
#     location:    str
#     url:         str
#     description: str          # raw description (work_mode + source appended later)
#     skills:      list
#     posted_at:   str          # raw string — normalised to date before DB insert
#     experience:  str
#     work_type:   str          # normalised → stored as "type" in DB
#     work_mode:   str          # NOT stored as its own column; appended to description
#     source:      str          # NOT stored as its own column; appended to description


# # ═══════════════════════════════════════════════════════════════════════════════
# #  FIELD EXTRACTION PRIMITIVES
# # ═══════════════════════════════════════════════════════════════════════════════

# def _t(el: Optional[Tag], default: str = "N/A") -> str:
#     return el.get_text(" ", strip=True) if el else default


# class MultiSelector:
#     def __init__(self, soup: BeautifulSoup):
#         self.soup = soup

#     def text(self, *selectors: str, default: str = "N/A") -> str:
#         for sel in selectors:
#             el = self.soup.select_one(sel)
#             if el:
#                 return el.get_text(" ", strip=True)
#         return default

#     def all_text(self, *selectors: str) -> list[str]:
#         for sel in selectors:
#             els = self.soup.select(sel)
#             if els:
#                 return [e.get_text(strip=True) for e in els]
#         return []

#     def attr(self, attr: str, *selectors: str, default: str = "N/A") -> str:
#         for sel in selectors:
#             el = self.soup.select_one(sel)
#             if el and el.get(attr):
#                 return el[attr].strip()
#         return default


# class LabelExtractor:
#     _PATTERNS = {
#         "experience": [
#             r"experience[:\s]+([^\n,|•·]{3,40})",
#             r"(\d+[\s-]+(?:to[\s-]+)?\d*\+?\s*years?)",
#             r"exp[:\s]+([^\n,|•·]{3,30})",
#         ],
#         "work_type": [
#             r"job\s+type[:\s]+([^\n,|•·]{3,30})",
#             r"employment\s+type[:\s]+([^\n,|•·]{3,30})",
#             r"role\s+type[:\s]+([^\n,|•·]{3,30})",
#             r"\b(full[\s-]?time|part[\s-]?time|contract|internship|freelance)\b",
#         ],
#         "work_mode": [
#             r"work\s+mode[:\s]+([^\n,|•·]{3,30})",
#             r"work\s+(?:from|type)[:\s]+([^\n,|•·]{3,30})",
#             r"\b(remote|hybrid|on[\s-]?site|work from home|wfh)\b",
#         ],
#         "posted_at": [
#             r"posted[:\s]+([^\n,|•·]{3,30})",
#             r"(\d+\s+(?:day|hour|week|month)s?\s+ago)",
#             r"date\s+posted[:\s]+([^\n,|•·]{3,30})",
#         ],
#     }

#     def __init__(self, text: str):
#         self._t   = text.lower()
#         self._raw = text

#     def get(self, key: str, default: str = "N/A") -> str:
#         for pat in self._PATTERNS.get(key, []):
#             m = re.search(pat, self._t, re.IGNORECASE)
#             if m:
#                 val   = (m.group(1) if m.lastindex else m.group(0)).strip()
#                 start = m.start(1 if m.lastindex else 0)
#                 end   = start + len(val)
#                 return self._raw[start:end].strip()
#         return default


# # ═══════════════════════════════════════════════════════════════════════════════
# #  NORMALISATION
# # ═══════════════════════════════════════════════════════════════════════════════

# _WORK_TYPE_MAP = {
#     "Full-time":  [r"\bfull[\s-]?time\b", r"\bpermanent\b", r"\bregular\b"],
#     "Part-time":  [r"\bpart[\s-]?time\b"],
#     "Contract":   [r"\bcontract\b", r"\bcontractual\b", r"\bc2h\b", r"\bc2c\b",
#                    r"\bconsulting\b", r"\btemporary\b", r"\bproject[\s-]based\b"],
#     "Internship": [r"\bintern(ship)?\b", r"\btrainee\b", r"\bgraduate\s+program\b",
#                    r"\bapprentice\b"],
#     "Freelance":  [r"\bfreelance\b", r"\bgig\b", r"\bfixed[\s-]?bid\b"],
# }

# _WORK_MODE_MAP = {
#     "Remote":  [r"\bremote\b", r"\bwork[\s-]from[\s-]home\b", r"\bwfh\b",
#                 r"\bfully[\s-]remote\b", r"\b100\s*%\s*remote\b", r"\bvirtual\b"],
#     "Hybrid":  [r"\bhybrid\b", r"\bpartially[\s-]remote\b",
#                 r"\bflexible\s+(?:work|location)\b",
#                 r"\b\d+\s+days?\s+(?:from\s+)?(?:home|office)\b"],
#     "On-site": [r"\bon[\s-]?site\b", r"\bon[\s-]?premise\b", r"\bin[\s-]?office\b",
#                 r"\bwork\s+from\s+office\b", r"\bwfo\b", r"\boffice\s+based\b"],
# }


# def _detect(text: str, pattern_map: dict, default: str) -> str:
#     t = text.lower()
#     for label, patterns in pattern_map.items():
#         if any(re.search(p, t) for p in patterns):
#             return label
#     return default


# def normalise_work_type(raw: str) -> str:
#     return _detect(raw, _WORK_TYPE_MAP, "Full-time")


# def normalise_work_mode(raw: str) -> str:
#     return _detect(raw, _WORK_MODE_MAP, "On-site")


# # ═══════════════════════════════════════════════════════════════════════════════
# #  DATE NORMALISATION
# # ═══════════════════════════════════════════════════════════════════════════════

# _TODAY = date.today()

# _RELATIVE_RE = re.compile(
#     r"(\d+)\s+(second|minute|hour|day|week|month|year)s?\s+ago", re.IGNORECASE
# )
# _DATE_FMTS = [
#     "%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y", "%m/%d/%Y",
#     "%b %d, %Y", "%B %d, %Y", "%d %b %Y", "%d %B %Y",
#     "%d %b", "%B %d",
# ]


# def _parse_date(raw: str) -> date:
#     """Convert raw posted_at string to a date; fall back to today."""
#     if not raw or raw == "N/A":
#         return _TODAY
#     raw = raw.strip()

#     # "X units ago"
#     m = _RELATIVE_RE.search(raw)
#     if m:
#         n, unit = int(m.group(1)), m.group(2).lower()
#         delta_map = {
#             "second": timedelta(seconds=n),
#             "minute": timedelta(minutes=n),
#             "hour":   timedelta(hours=n),
#             "day":    timedelta(days=n),
#             "week":   timedelta(weeks=n),
#             "month":  timedelta(days=n * 30),
#             "year":   timedelta(days=n * 365),
#         }
#         return (_TODAY - delta_map.get(unit, timedelta(0)))

#     for fmt in _DATE_FMTS:
#         try:
#             d = datetime.strptime(raw, fmt).date()
#             # If year is missing in format, assume current year
#             if d.year == 1900:
#                 d = d.replace(year=_TODAY.year)
#             return d
#         except ValueError:
#             continue

#     # ISO-like prefix  "2024-04-01T…"
#     iso_m = re.match(r"(\d{4}-\d{2}-\d{2})", raw)
#     if iso_m:
#         try:
#             return datetime.strptime(iso_m.group(1), "%Y-%m-%d").date()
#         except ValueError:
#             pass

#     return _TODAY


# # ═══════════════════════════════════════════════════════════════════════════════
# #  SKILL EXTRACTION  (110 skills, word-boundary safe)
# # ═══════════════════════════════════════════════════════════════════════════════

# _SKILLS_VOCAB = [
#     # Languages
#     "python","java","javascript","typescript","golang","ruby","php","swift",
#     "kotlin","scala","rust","c++","c#","r","perl","haskell","elixir","dart",
#     # Frontend
#     "react","angular","vue","svelte","next.js","nuxt","redux","webpack","vite",
#     "html","css","sass","tailwind","bootstrap","jquery","graphql",
#     # Backend / frameworks
#     "node.js","django","flask","fastapi","spring","spring boot","express",
#     "laravel","rails","asp.net",".net","nestjs","strapi","grpc","rest api",
#     # Data / ML / AI
#     "machine learning","deep learning","nlp","computer vision","llm","pytorch",
#     "tensorflow","keras","scikit-learn","xgboost","lightgbm","pandas","numpy",
#     "spark","hadoop","kafka","airflow","dbt","mlflow","hugging face",
#     # Databases
#     "sql","mysql","postgresql","mongodb","redis","elasticsearch","cassandra",
#     "dynamodb","oracle","sqlite","neo4j","snowflake","bigquery","redshift",
#     # Cloud / DevOps / Infra
#     "aws","azure","gcp","docker","kubernetes","terraform","ansible","jenkins",
#     "github actions","gitlab ci","ci/cd","linux","bash","nginx","rabbitmq",
#     "prometheus","grafana","datadog","splunk","argocd",
#     # Mobile
#     "android","ios","flutter","react native","xamarin",
#     # Tools / practices
#     "git","agile","scrum","jira","figma","postman","selenium","cypress",
#     "pytest","junit","sonarqube","microservices","system design",
# ]

# _SKILL_RE = {
#     skill: re.compile(
#         r"(?<![a-z0-9\-])" + re.escape(skill) + r"(?![a-z0-9\-])",
#         re.IGNORECASE,
#     )
#     for skill in _SKILLS_VOCAB
# }


# def extract_skills(text: str) -> list[str]:
#     if not text:
#         return []
#     return [skill.title() for skill, pat in _SKILL_RE.items() if pat.search(text)]


# # ═══════════════════════════════════════════════════════════════════════════════
# #  DESCRIPTION BUILDER  — appends work_mode + source as a metadata footer
# # ═══════════════════════════════════════════════════════════════════════════════

# def _build_description(raw_desc: str, work_mode: str, source: str) -> str:
#     """
#     Combine the scraped description with work_mode and source metadata.
#     Format:
#         <raw description>

#         ---
#         Work Mode: Remote
#         Source: LinkedIn
#     """
#     footer_parts = []
#     if work_mode and work_mode != "N/A":
#         footer_parts.append(f"Work Mode: {work_mode}")
#     if source and source != "N/A":
#         footer_parts.append(f"Source: {source}")

#     if footer_parts:
#         return (raw_desc or "").rstrip() + "\n\n---\n" + "\n".join(footer_parts)
#     return raw_desc or ""


# # ═══════════════════════════════════════════════════════════════════════════════
# #  PER-SITE PARSERS
# # ═══════════════════════════════════════════════════════════════════════════════

# # ── 1. Naukri ─────────────────────────────────────────────────────────────────
# def _parse_naukri(r) -> Optional[_Job]:
#     j = r.raw_json
#     if not j:
#         return None

#     title   = j.get("title", "N/A")
#     company = j.get("companyName", "N/A")

#     ph         = {p.get("type", ""): p.get("label", "N/A")
#                   for p in j.get("placeholders", [])}
#     location   = ph.get("location", "N/A")
#     experience = ph.get("experience", "N/A")

#     skills_raw = j.get("keySkills", {})
#     if isinstance(skills_raw, dict):
#         api_skills = [s.get("label", "") for s in skills_raw.get("model", [])]
#     elif isinstance(skills_raw, list):
#         api_skills = [s.get("label", s) if isinstance(s, dict) else str(s) for s in skills_raw]
#     else:
#         api_skills = []
#     api_skills = [s for s in api_skills if s]

#     det     = BeautifulSoup(r.detail_html, "lxml") if r.detail_html else None
#     desc_el = (det.select_one("div.styles_JDC__dang-inner-html__h0K4t") or
#                det.select_one("div.job-desc") or
#                det.select_one("section.styles_job-desc-container__txpYf") or
#                det.select_one("div[class*='job-desc']")) if det else None
#     raw_desc    = _t(desc_el) if desc_el else j.get("jobDescription", "N/A")
#     skills      = api_skills or extract_skills(raw_desc)

#     labels     = " ".join(str(v) for v in j.get("label", []))
#     type_hints = labels + " " + j.get("jobtype", "") + " " + title
#     mode_hints = labels + " " + location + " " + raw_desc[:500]

#     posted_raw = j.get("footerPlaceholderLabel", [])
#     posted_at  = posted_raw[0].get("label", "N/A") if posted_raw else j.get("createdDate", "N/A")

#     return _Job(
#         title=title, company=company, location=location,
#         url=r.detail_url, description=raw_desc, skills=skills,
#         posted_at=posted_at, experience=experience,
#         work_type=normalise_work_type(type_hints),
#         work_mode=normalise_work_mode(mode_hints),
#         source="Naukri",
#     )


# # ── 2. Foundit ────────────────────────────────────────────────────────────────
# def _parse_foundit(r) -> Optional[_Job]:
#     j = r.raw_json
#     if not j:
#         return None

#     title      = j.get("jobTitle",    j.get("title",    "N/A"))
#     company    = j.get("companyName", j.get("company",  "N/A"))
#     location   = j.get("location",    j.get("city",     "N/A"))
#     experience = j.get("experience",  j.get("expRange", "N/A"))
#     posted_at  = j.get("postedDate",  j.get("date",     "N/A"))

#     raw_skills = j.get("skills", j.get("keySkills", []))
#     if isinstance(raw_skills, str):
#         api_skills = [s.strip() for s in raw_skills.split(",") if s.strip()]
#     elif isinstance(raw_skills, list):
#         api_skills = [s.get("skillName", s) if isinstance(s, dict) else str(s) for s in raw_skills]
#     else:
#         api_skills = []

#     det     = BeautifulSoup(r.detail_html, "lxml") if r.detail_html else None
#     desc_el = (det.select_one("div.jobDescriptionContent") or
#                det.select_one("div[class*='desc']") or
#                det.select_one("div[class*='jd']")) if det else None
#     raw_desc = _t(desc_el) if desc_el else j.get("jobDescription", "N/A")
#     skills   = api_skills or extract_skills(raw_desc)

#     type_hints = j.get("jobType", "")  + " " + title
#     mode_hints = j.get("workMode", "") + " " + location + " " + raw_desc[:500]

#     return _Job(
#         title=title, company=company, location=location,
#         url=r.detail_url, description=raw_desc, skills=skills,
#         posted_at=posted_at, experience=experience,
#         work_type=normalise_work_type(type_hints),
#         work_mode=normalise_work_mode(mode_hints),
#         source="Foundit",
#     )


# # ── 3. Indeed ─────────────────────────────────────────────────────────────────
# def _parse_indeed(r) -> Optional[_Job]:
#     det = BeautifulSoup(r.detail_html, "lxml") if r.detail_html else None
#     ms  = MultiSelector(det) if det else None
#     le  = LabelExtractor((det.get_text(" ") if det else "") + " " + str(r.raw_json))

#     j       = r.raw_json
#     title   = j.get("displayTitle", j.get("normTitle", "N/A")) if j else "N/A"
#     company = j.get("company", "N/A") if j else "N/A"
#     location = j.get("formattedLocation", j.get("jobLocationModel", {}).get("formattedLocation", "N/A")) if j else "N/A"

#     if title == "N/A" and ms:
#         title    = ms.text("h1.jobsearch-JobInfoHeader-title",
#                            "h1[data-testid='jobsearch-JobInfoHeader-title']")
#         company  = ms.text("div[data-testid='inlineHeader-companyName'] a", "span.companyName")
#         location = ms.text("div[data-testid='job-location']", "div.companyLocation")

#     desc_el  = (det.select_one("div#jobDescriptionText") or
#                 det.select_one("div[class*='jobsearch-jobDescriptionText']") or
#                 det.select_one("div[data-testid='jobDescription']")) if det else None
#     raw_desc = _t(desc_el)
#     skills   = extract_skills(raw_desc)

#     experience = le.get("experience")
#     posted_at  = (j.get("formattedRelativeTime", "N/A") if j else "N/A") or le.get("posted_at")
#     type_hints = le.get("work_type") + " " + title
#     mode_hints = le.get("work_mode") + " " + location + " " + raw_desc[:500]

#     return _Job(
#         title=title, company=company, location=location,
#         url=r.detail_url, description=raw_desc, skills=skills,
#         posted_at=posted_at, experience=experience,
#         work_type=normalise_work_type(type_hints),
#         work_mode=normalise_work_mode(mode_hints),
#         source="Indeed",
#     )


# # ── 4. Internshala ────────────────────────────────────────────────────────────
# def _parse_internshala(r) -> Optional[_Job]:
#     card = BeautifulSoup(r.listing_html, "lxml")
#     det  = BeautifulSoup(r.detail_html,  "lxml") if r.detail_html else None
#     ms_c = MultiSelector(card)
#     ms_d = MultiSelector(det) if det else None
#     le   = LabelExtractor(det.get_text(" ") if det else "")

#     title   = ms_c.text("h3.job-internship-name a", "h3 a", "a.job-title-href")
#     company = ms_c.text("p.company-name a", "span.company-name", "p.company a")
#     loc_raw = ms_c.text("div.locations span a", "span.location-link", "div.location span")
#     location = loc_raw if loc_raw != "N/A" else (
#         ms_d.text("div.location-link", "span.location") if ms_d else "N/A"
#     )

#     desc_el  = (det.select_one("div.internship_details") or
#                 det.select_one("div.about-internship") or
#                 det.select_one("div[class*='details-container']")) if det else None
#     raw_desc = _t(desc_el)

#     skill_tags = det.select("div.round_tabs_container a, span.tag, div.skills_container span") if det else []
#     skills     = ([s.get_text(strip=True) for s in skill_tags if s.get_text(strip=True)]
#                   or extract_skills(raw_desc))

#     posted_at  = ms_c.text("div.posted_by_container div:last-child", "span.posted-time",
#                             default=le.get("posted_at"))
#     experience = ms_c.text("div.other_detail_item div:last-child", "span.exp",
#                             default=le.get("experience"))
#     type_hints = title + " " + ms_c.text("span.job-type", "span.part_time_job", default="")
#     mode_hints = loc_raw + " " + raw_desc[:500]

#     return _Job(
#         title=title, company=company, location=location,
#         url=r.detail_url, description=raw_desc, skills=skills,
#         posted_at=posted_at, experience=experience,
#         work_type=normalise_work_type(type_hints),
#         work_mode=normalise_work_mode(mode_hints),
#         source="Internshala",
#     )


# # ── 5. TimesJobs ──────────────────────────────────────────────────────────────
# def _parse_timesjobs(r) -> Optional[_Job]:
#     card = BeautifulSoup(r.listing_html, "lxml")
#     det  = BeautifulSoup(r.detail_html,  "lxml") if r.detail_html else None
#     ms_c = MultiSelector(card)
#     le   = LabelExtractor(det.get_text(" ") if det else "")

#     title   = ms_c.text("h2 a", "h3.position a", "a.position")
#     company = ms_c.text("h3.joblist-comp-name", "span.company-name", "p.company")
#     loc_raw = ms_c.text("ul.top-jd-dtl li:last-child", "span.location", "li.location")

#     desc_el  = (det.select_one("div.jd-desc") or
#                 det.select_one("div[class*='job-desc']") or
#                 det.select_one("div.description")) if det else None
#     raw_desc = _t(desc_el)

#     skill_tags = det.select("span.srp-skills, span.skills, div.key-skills span") if det else []
#     skills     = ([s.get_text(strip=True) for s in skill_tags if s.get_text(strip=True)]
#                   or extract_skills(raw_desc))

#     posted_at  = ms_c.text("span.sim-posted span", "span.posted", default=le.get("posted_at"))
#     experience = ms_c.text("ul.top-jd-dtl li:first-child", "span.exp", default=le.get("experience"))
#     type_raw   = ms_c.text("span.job-type", default=le.get("work_type"))

#     return _Job(
#         title=title, company=company, location=loc_raw,
#         url=r.detail_url, description=raw_desc, skills=skills,
#         posted_at=posted_at, experience=experience,
#         work_type=normalise_work_type(type_raw + " " + title),
#         work_mode=normalise_work_mode(loc_raw + " " + raw_desc[:500]),
#         source="TimesJobs",
#     )


# # ── 6. Shine ──────────────────────────────────────────────────────────────────
# def _parse_shine(r) -> Optional[_Job]:
#     card = BeautifulSoup(r.listing_html, "lxml")
#     det  = BeautifulSoup(r.detail_html,  "lxml") if r.detail_html else None
#     ms_c = MultiSelector(card)
#     le   = LabelExtractor(det.get_text(" ") if det else "")

#     title   = ms_c.text("h3 a", "h2 a", "a[href*='/job-detail']")
#     company = ms_c.text("span.company-name", "span[class*='company']", "p.company")
#     loc_raw = ms_c.text("span.location", "li.location", "span[class*='location']")

#     desc_el  = (det.select_one("div.job-description") or
#                 det.select_one("div[class*='description']") or
#                 det.select_one("div[class*='jd-text']")) if det else None
#     raw_desc = _t(desc_el)

#     skill_tags = det.select("ul.skills li, div.skills-wrap span, span[class*='skill']") if det else []
#     skills     = ([s.get_text(strip=True) for s in skill_tags if s.get_text(strip=True)]
#                   or extract_skills(raw_desc))

#     posted_at  = ms_c.text("span.posted-date", "span[class*='posted']", default=le.get("posted_at"))
#     experience = ms_c.text("span.experience",  "span[class*='exp']",    default=le.get("experience"))
#     type_raw   = (" ".join(MultiSelector(det).all_text("span[class*='type']", "li[class*='type']"))
#                   if det else "")

#     return _Job(
#         title=title, company=company, location=loc_raw,
#         url=r.detail_url, description=raw_desc, skills=skills,
#         posted_at=posted_at, experience=experience,
#         work_type=normalise_work_type(type_raw + " " + title + " " + le.get("work_type")),
#         work_mode=normalise_work_mode(loc_raw + " " + raw_desc[:500] + " " + le.get("work_mode")),
#         source="Shine",
#     )


# # ── 7. Hirist ─────────────────────────────────────────────────────────────────
# def _parse_hirist(r) -> Optional[_Job]:
#     card = BeautifulSoup(r.listing_html, "lxml")
#     det  = BeautifulSoup(r.detail_html,  "lxml") if r.detail_html else None
#     ms_c = MultiSelector(card)
#     le   = LabelExtractor(det.get_text(" ") if det else "")

#     title   = ms_c.text("h2.job-title a", "h3 a", "a[href*='/j/']")
#     company = ms_c.text("span.company-name", "a.company", "div.company-info span")
#     loc_raw = ms_c.text("span.job-location", "span.location", "li.location")

#     desc_el  = (det.select_one("div.job-description") or
#                 det.select_one("div[class*='desc']")) if det else None
#     raw_desc = _t(desc_el)

#     skill_tags = det.select("div.skills-section span, a.skill-tag, span.skill") if det else []
#     skills     = ([s.get_text(strip=True) for s in skill_tags if s.get_text(strip=True)]
#                   or extract_skills(raw_desc))

#     posted_at  = ms_c.text("span.posted-time", "span[class*='posted']", default=le.get("posted_at"))
#     experience = ms_c.text("span.job-exp",      "span[class*='exp']",   default=le.get("experience"))
#     type_raw   = ms_c.text("span.job-type",     default=le.get("work_type"))

#     return _Job(
#         title=title, company=company, location=loc_raw,
#         url=r.detail_url, description=raw_desc, skills=skills,
#         posted_at=posted_at, experience=experience,
#         work_type=normalise_work_type(type_raw + " " + title),
#         work_mode=normalise_work_mode(loc_raw + " " + raw_desc[:500]),
#         source="Hirist",
#     )


# # ── 8. LinkedIn ───────────────────────────────────────────────────────────────
# def _parse_linkedin(r) -> Optional[_Job]:
#     card = BeautifulSoup(r.listing_html, "lxml")
#     det  = BeautifulSoup(r.detail_html,  "lxml") if r.detail_html else None
#     ms_c = MultiSelector(card)
#     ms_d = MultiSelector(det) if det else None
#     le   = LabelExtractor(det.get_text(" ") if det else "")

#     title   = ms_c.text("h3.base-search-card__title", "h3 a", "span.sr-only")
#     company = ms_c.text("h4.base-search-card__subtitle a", "a.hidden-nested-link", "h4 a")
#     loc_raw = ms_c.text("span.job-search-card__location", "span[class*='location']")

#     posted_el = card.select_one("time")
#     posted_at = (posted_el.get("datetime", posted_el.get_text(strip=True))
#                  if posted_el else le.get("posted_at"))

#     desc_el  = (det.select_one("div.description__text") or
#                 det.select_one("div[class*='description__text']") or
#                 det.select_one("article.job-view-layout")) if det else None
#     raw_desc = _t(desc_el)

#     skill_tags = det.select("li.job-details-skill-match-status-list__skill, span[class*='skill']") if det else []
#     skills     = [s.get_text(strip=True) for s in skill_tags] or extract_skills(raw_desc)

#     criteria   = det.select("li.description__job-criteria-item") if det else []
#     criteria_d = {}
#     for c in criteria:
#         label = c.select_one("h3")
#         value = c.select_one("span")
#         if label and value:
#             criteria_d[label.get_text(strip=True).lower()] = value.get_text(strip=True)

#     experience = criteria_d.get("seniority level", le.get("experience"))
#     type_hints = criteria_d.get("employment type", "") + " " + title + " " + le.get("work_type")
#     mode_hints = (criteria_d.get("job function", "") + " " + loc_raw
#                   + " " + raw_desc[:500] + " " + le.get("work_mode"))

#     return _Job(
#         title=title, company=company, location=loc_raw,
#         url=r.detail_url, description=raw_desc, skills=skills,
#         posted_at=posted_at, experience=experience,
#         work_type=normalise_work_type(type_hints),
#         work_mode=normalise_work_mode(mode_hints),
#         source="LinkedIn",
#     )


# # ── 9. Glassdoor ──────────────────────────────────────────────────────────────
# def _parse_glassdoor(r) -> Optional[_Job]:
#     card = BeautifulSoup(r.listing_html, "lxml")
#     det  = BeautifulSoup(r.detail_html,  "lxml") if r.detail_html else None
#     ms_c = MultiSelector(card)
#     le   = LabelExtractor(det.get_text(" ") if det else "")

#     title   = ms_c.text("a.jobLink span", "h3[data-test='job-title']",
#                          "a[data-test='job-link'] span")
#     company = ms_c.text("h4[data-test='emp-name']", "div.d-flex span:first-child",
#                          "span[class*='employer']")
#     loc_raw = ms_c.text("span.loc", "div[data-test='emp-location']", "span[class*='location']")
#     posted_at = ms_c.text("div.d-flex.align-items-end div", "span[data-test='job-age']",
#                            default=le.get("posted_at"))

#     desc_el  = (det.select_one("div.jobDescriptionContent") or
#                 det.select_one("div[class*='JobDesc']") or
#                 det.select_one("div[data-test='jobDescription']")) if det else None
#     raw_desc = _t(desc_el)
#     skills   = extract_skills(raw_desc)

#     type_raw = ms_c.text("span[data-test='job-type']", default=le.get("work_type"))

#     return _Job(
#         title=title, company=company, location=loc_raw,
#         url=r.detail_url, description=raw_desc, skills=skills,
#         posted_at=posted_at, experience=le.get("experience"),
#         work_type=normalise_work_type(type_raw + " " + title),
#         work_mode=normalise_work_mode(loc_raw + " " + raw_desc[:500] + " " + le.get("work_mode")),
#         source="Glassdoor",
#     )


# # ── 10. Wellfound ─────────────────────────────────────────────────────────────
# def _parse_wellfound(r) -> Optional[_Job]:
#     card = BeautifulSoup(r.listing_html, "lxml")
#     det  = BeautifulSoup(r.detail_html,  "lxml") if r.detail_html else None
#     ms_c = MultiSelector(card)
#     le   = LabelExtractor(det.get_text(" ") if det else "")

#     title   = ms_c.text("a[data-test='job-link']", "a.font-semibold", "h2 a", "a[href*='/jobs/']")
#     company = ms_c.text("h2", "span[class*='company']", "div[class*='startup'] h2")
#     loc_raw = ms_c.text("span[title]", "span[class*='location']", "div[class*='location'] span")

#     desc_el  = (det.select_one("div.jobDescription") or
#                 det.select_one("div[class*='jobDesc']") or
#                 det.select_one("section[class*='description']")) if det else None
#     raw_desc = _t(desc_el)

#     skill_tags = det.select("a[data-test='Skill'], span[class*='tag'], a[class*='skill']") if det else []
#     skills     = [s.get_text(strip=True) for s in skill_tags] or extract_skills(raw_desc)

#     type_raw = ms_c.text("span.text-ui-100", "span[class*='type']", default=le.get("work_type"))

#     return _Job(
#         title=title, company=company, location=loc_raw,
#         url=r.detail_url, description=raw_desc, skills=skills,
#         posted_at=le.get("posted_at"), experience=le.get("experience"),
#         work_type=normalise_work_type(type_raw + " " + title),
#         work_mode=normalise_work_mode(type_raw + " " + loc_raw + " " + raw_desc[:500]),
#         source="Wellfound",
#     )


# # ═══════════════════════════════════════════════════════════════════════════════
# #  DISPATCH + QUALITY PIPELINE
# # ═══════════════════════════════════════════════════════════════════════════════

# _PARSERS = {
#     "Naukri":      _parse_naukri,
#     "Foundit":     _parse_foundit,
#     "Indeed":      _parse_indeed,
#     "Internshala": _parse_internshala,
#     "TimesJobs":   _parse_timesjobs,
#     "Shine":       _parse_shine,
#     "Hirist":      _parse_hirist,
#     "LinkedIn":    _parse_linkedin,
#     "Glassdoor":   _parse_glassdoor,
#     "Wellfound":   _parse_wellfound,
# }

# _REQUIRED    = {"title", "company", "url"}
# _MAX_MISSING = 4


# def _quality_ok(job: _Job) -> bool:
#     d = asdict(job)
#     for f in _REQUIRED:
#         if not d[f] or d[f] == "N/A":
#             return False
#     optional = {k: v for k, v in d.items()
#                 if k not in _REQUIRED and k not in ("skills", "source", "work_mode", "embedding")}
#     missing  = sum(1 for v in optional.values() if not v or v == "N/A")
#     return missing <= _MAX_MISSING


# def _dedup(jobs: list[_Job]) -> list[_Job]:
#     seen, out = set(), []
#     for j in jobs:
#         key = (j.title.lower().strip(), j.company.lower().strip(), j.source)
#         if key not in seen:
#             seen.add(key)
#             out.append(j)
#     return out


# def _to_db_dict(job: _Job,model) -> dict:
#     """
#     Convert internal _Job to the exact dict shape expected by Database.insert_job.

#     DB columns:  title, company, location, url, posted_at (DATE),
#                  experience, type, embedding (vector), description, skills (text[])
#     """
#     description = _build_description(job.description, job.work_mode, job.source)
#     embed_text  = f"{job.title} {job.company} {description} {job.location} {job.skills}"
#     return {
#         "title":       job.title,
#         "company":     job.company,
#         "location":    job.location if job.location not in ("N/A", "") else "Worldwide",
#         "url":         job.url,
#         "posted_at":   _parse_date(job.posted_at),  # date object
#         "experience":  job.experience if job.experience != "N/A" else None,
#         "type":        job.work_type,
#         "embedding":   get_embedding(text=embed_text,model=model),
#         "description": description,
#         "skills":      job.skills,
#     }


# # ═══════════════════════════════════════════════════════════════════════════════
# #  PUBLIC API
# # ═══════════════════════════════════════════════════════════════════════════════

# def scrape_all(crawl_results,model) -> list[dict]:
#     """
#     Parse a list of CrawlResult objects (from crawler.crawl_all) and return
#     a list of dicts ready to be passed to Database.insert_job(conn, cursor, jobs).

#     Each dict has keys:
#         title, company, location, url, posted_at, experience,
#         type, embedding, description, skills
#     """
#     jobs:    list[_Job] = []
#     dropped: dict       = {}

#     for r in crawl_results:
#         parser = _PARSERS.get(r.source)
#         if not parser:
#             log.warning("No parser for source: %s", r.source)
#             continue
#         try:
#             job = parser(r)
#             if job is None:
#                 dropped[r.source] = dropped.get(r.source, 0) + 1
#                 continue
#             if not _quality_ok(job):
#                 dropped[r.source] = dropped.get(r.source, 0) + 1
#                 log.debug("Quality rejected [%s]: %r / %r", r.source, job.title, job.company)
#                 continue
#             jobs.append(job)
#         except Exception as exc:
#             log.error("[%s] parse error: %s", r.source, exc, exc_info=True)
#             dropped[r.source] = dropped.get(r.source, 0) + 1

#     jobs = _dedup(jobs)

#     if jobs:
#         log.info("=== Scrape complete: %d jobs (dropped: %s) ===",
#                  len(jobs), dropped or "none")

#     return [_to_db_dict(j,model) for j in jobs]


"""
scraper.py — LinkedIn-only parser
==================================

DB Schema (public."Jobs"):
  title       str
  company     str
  location    str        default 'Worldwide'
  url         str
  description str        ← includes Work Mode and Source appended as metadata
  skills      list[str]
  posted_at   DATE
  experience  str
  type        str        ← normalised work type  (Full-time | Part-time | Contract | Internship | Freelance)
  embedding   vector(384)

Fields work_mode and source are folded into description as a footer block.
Call scrape_all(crawl_results) → list[dict] ready for Database.insert_job().
"""

import logging
import re
from dataclasses import asdict, dataclass, field
from datetime import date, datetime, timedelta
from typing import Optional

from bs4 import BeautifulSoup, Tag
from .Text_embedding import get_embedding

log = logging.getLogger("scraper")


# ═══════════════════════════════════════════════════════════════════════════════
#  INTERNAL JOB DATACLASS
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class _Job:
    title:       str
    company:     str
    location:    str
    url:         str
    description: str          # raw description (work_mode + source appended later)
    skills:      list
    posted_at:   str          # raw string — normalised to date before DB insert
    experience:  str
    work_type:   str          # normalised → stored as "type" in DB
    work_mode:   str          # NOT stored as its own column; appended to description
    source:      str          # NOT stored as its own column; appended to description


# ═══════════════════════════════════════════════════════════════════════════════
#  FIELD EXTRACTION PRIMITIVES
# ═══════════════════════════════════════════════════════════════════════════════

def _t(el: Optional[Tag], default: str = "N/A") -> str:
    return el.get_text(" ", strip=True) if el else default


class MultiSelector:
    def __init__(self, soup: BeautifulSoup):
        self.soup = soup

    def text(self, *selectors: str, default: str = "N/A") -> str:
        for sel in selectors:
            el = self.soup.select_one(sel)
            if el:
                return el.get_text(" ", strip=True)
        return default

    def all_text(self, *selectors: str) -> list[str]:
        for sel in selectors:
            els = self.soup.select(sel)
            if els:
                return [e.get_text(strip=True) for e in els]
        return []

    def attr(self, attr: str, *selectors: str, default: str = "N/A") -> str:
        for sel in selectors:
            el = self.soup.select_one(sel)
            if el and el.get(attr):
                return el[attr].strip()
        return default


class LabelExtractor:
    _PATTERNS = {
        "experience": [
            r"experience[:\s]+([^\n,|•·]{3,40})",
            r"(\d+[\s-]+(?:to[\s-]+)?\d*\+?\s*years?)",
            r"exp[:\s]+([^\n,|•·]{3,30})",
        ],
        "work_type": [
            r"job\s+type[:\s]+([^\n,|•·]{3,30})",
            r"employment\s+type[:\s]+([^\n,|•·]{3,30})",
            r"role\s+type[:\s]+([^\n,|•·]{3,30})",
            r"\b(full[\s-]?time|part[\s-]?time|contract|internship|freelance)\b",
        ],
        "work_mode": [
            r"work\s+mode[:\s]+([^\n,|•·]{3,30})",
            r"work\s+(?:from|type)[:\s]+([^\n,|•·]{3,30})",
            r"\b(remote|hybrid|on[\s-]?site|work from home|wfh)\b",
        ],
        "posted_at": [
            r"posted[:\s]+([^\n,|•·]{3,30})",
            r"(\d+\s+(?:day|hour|week|month)s?\s+ago)",
            r"date\s+posted[:\s]+([^\n,|•·]{3,30})",
        ],
    }

    def __init__(self, text: str):
        self._t   = text.lower()
        self._raw = text

    def get(self, key: str, default: str = "N/A") -> str:
        for pat in self._PATTERNS.get(key, []):
            m = re.search(pat, self._t, re.IGNORECASE)
            if m:
                val   = (m.group(1) if m.lastindex else m.group(0)).strip()
                start = m.start(1 if m.lastindex else 0)
                end   = start + len(val)
                return self._raw[start:end].strip()
        return default


# ═══════════════════════════════════════════════════════════════════════════════
#  NORMALISATION
# ═══════════════════════════════════════════════════════════════════════════════

_WORK_TYPE_MAP = {
    "Full-time":  [r"\bfull[\s-]?time\b", r"\bpermanent\b", r"\bregular\b"],
    "Part-time":  [r"\bpart[\s-]?time\b"],
    "Contract":   [r"\bcontract\b", r"\bcontractual\b", r"\bc2h\b", r"\bc2c\b",
                   r"\bconsulting\b", r"\btemporary\b", r"\bproject[\s-]based\b"],
    "Internship": [r"\bintern(ship)?\b", r"\btrainee\b", r"\bgraduate\s+program\b",
                   r"\bapprentice\b"],
    "Freelance":  [r"\bfreelance\b", r"\bgig\b", r"\bfixed[\s-]?bid\b"],
}

_WORK_MODE_MAP = {
    "Remote":  [r"\bremote\b", r"\bwork[\s-]from[\s-]home\b", r"\bwfh\b",
                r"\bfully[\s-]remote\b", r"\b100\s*%\s*remote\b", r"\bvirtual\b"],
    "Hybrid":  [r"\bhybrid\b", r"\bpartially[\s-]remote\b",
                r"\bflexible\s+(?:work|location)\b",
                r"\b\d+\s+days?\s+(?:from\s+)?(?:home|office)\b"],
    "On-site": [r"\bon[\s-]?site\b", r"\bon[\s-]?premise\b", r"\bin[\s-]?office\b",
                r"\bwork\s+from\s+office\b", r"\bwfo\b", r"\boffice\s+based\b"],
}


def _detect(text: str, pattern_map: dict, default: str) -> str:
    t = text.lower()
    for label, patterns in pattern_map.items():
        if any(re.search(p, t) for p in patterns):
            return label
    return default


def normalise_work_type(raw: str) -> str:
    return _detect(raw, _WORK_TYPE_MAP, "Full-time")


def normalise_work_mode(raw: str) -> str:
    return _detect(raw, _WORK_MODE_MAP, "On-site")


# ═══════════════════════════════════════════════════════════════════════════════
#  DATE NORMALISATION
# ═══════════════════════════════════════════════════════════════════════════════

_TODAY = date.today()

_RELATIVE_RE = re.compile(
    r"(\d+)\s+(second|minute|hour|day|week|month|year)s?\s+ago", re.IGNORECASE
)
_DATE_FMTS = [
    "%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y", "%m/%d/%Y",
    "%b %d, %Y", "%B %d, %Y", "%d %b %Y", "%d %B %Y",
    "%d %b", "%B %d",
]


def _parse_date(raw: str) -> date:
    """Convert raw posted_at string to a date; fall back to today."""
    if not raw or raw == "N/A":
        return _TODAY
    raw = raw.strip()

    m = _RELATIVE_RE.search(raw)
    if m:
        n, unit = int(m.group(1)), m.group(2).lower()
        delta_map = {
            "second": timedelta(seconds=n),
            "minute": timedelta(minutes=n),
            "hour":   timedelta(hours=n),
            "day":    timedelta(days=n),
            "week":   timedelta(weeks=n),
            "month":  timedelta(days=n * 30),
            "year":   timedelta(days=n * 365),
        }
        return (_TODAY - delta_map.get(unit, timedelta(0)))

    for fmt in _DATE_FMTS:
        try:
            d = datetime.strptime(raw, fmt).date()
            if d.year == 1900:
                d = d.replace(year=_TODAY.year)
            return d
        except ValueError:
            continue

    iso_m = re.match(r"(\d{4}-\d{2}-\d{2})", raw)
    if iso_m:
        try:
            return datetime.strptime(iso_m.group(1), "%Y-%m-%d").date()
        except ValueError:
            pass

    return _TODAY


# ═══════════════════════════════════════════════════════════════════════════════
#  SKILL EXTRACTION
# ═══════════════════════════════════════════════════════════════════════════════

_SKILLS_VOCAB = [
    # Languages
    "python","java","javascript","typescript","golang","ruby","php","swift",
    "kotlin","scala","rust","c++","c#","r","perl","haskell","elixir","dart",
    # Frontend
    "react","angular","vue","svelte","next.js","nuxt","redux","webpack","vite",
    "html","css","sass","tailwind","bootstrap","jquery","graphql",
    # Backend / frameworks
    "node.js","django","flask","fastapi","spring","spring boot","express",
    "laravel","rails","asp.net",".net","nestjs","strapi","grpc","rest api",
    # Data / ML / AI
    "machine learning","deep learning","nlp","computer vision","llm","pytorch",
    "tensorflow","keras","scikit-learn","xgboost","lightgbm","pandas","numpy",
    "spark","hadoop","kafka","airflow","dbt","mlflow","hugging face",
    # Databases
    "sql","mysql","postgresql","mongodb","redis","elasticsearch","cassandra",
    "dynamodb","oracle","sqlite","neo4j","snowflake","bigquery","redshift",
    # Cloud / DevOps / Infra
    "aws","azure","gcp","docker","kubernetes","terraform","ansible","jenkins",
    "github actions","gitlab ci","ci/cd","linux","bash","nginx","rabbitmq",
    "prometheus","grafana","datadog","splunk","argocd",
    # Mobile
    "android","ios","flutter","react native","xamarin",
    # Tools / practices
    "git","agile","scrum","jira","figma","postman","selenium","cypress",
    "pytest","junit","sonarqube","microservices","system design",
]

_SKILL_RE = {
    skill: re.compile(
        r"(?<![a-z0-9\-])" + re.escape(skill) + r"(?![a-z0-9\-])",
        re.IGNORECASE,
    )
    for skill in _SKILLS_VOCAB
}


def extract_skills(text: str) -> list[str]:
    if not text:
        return []
    return [skill.title() for skill, pat in _SKILL_RE.items() if pat.search(text)]


# ═══════════════════════════════════════════════════════════════════════════════
#  DESCRIPTION BUILDER
# ═══════════════════════════════════════════════════════════════════════════════

def _build_description(raw_desc: str, work_mode: str, source: str) -> str:
    footer_parts = []
    if work_mode and work_mode != "N/A":
        footer_parts.append(f"Work Mode: {work_mode}")
    if source and source != "N/A":
        footer_parts.append(f"Source: {source}")

    if footer_parts:
        return (raw_desc or "").rstrip() + "\n\n---\n" + "\n".join(footer_parts)
    return raw_desc or ""


# ═══════════════════════════════════════════════════════════════════════════════
#  LINKEDIN PARSER
# ═══════════════════════════════════════════════════════════════════════════════

def _parse_linkedin(r) -> Optional[_Job]:
    card = BeautifulSoup(r.listing_html, "lxml")
    det  = BeautifulSoup(r.detail_html,  "lxml") if r.detail_html else None
    ms_c = MultiSelector(card)
    ms_d = MultiSelector(det) if det else None
    le   = LabelExtractor(det.get_text(" ") if det else "")

    title   = ms_c.text("h3.base-search-card__title", "h3 a", "span.sr-only")
    company = ms_c.text("h4.base-search-card__subtitle a", "a.hidden-nested-link", "h4 a")
    loc_raw = ms_c.text("span.job-search-card__location", "span[class*='location']")

    posted_el = card.select_one("time")
    posted_at = (posted_el.get("datetime", posted_el.get_text(strip=True))
                 if posted_el else le.get("posted_at"))

    desc_el  = (det.select_one("div.description__text") or
                det.select_one("div[class*='description__text']") or
                det.select_one("article.job-view-layout")) if det else None
    raw_desc = _t(desc_el)

    skill_tags = det.select("li.job-details-skill-match-status-list__skill, span[class*='skill']") if det else []
    skills     = [s.get_text(strip=True) for s in skill_tags] or extract_skills(raw_desc)

    criteria   = det.select("li.description__job-criteria-item") if det else []
    criteria_d = {}
    for c in criteria:
        label = c.select_one("h3")
        value = c.select_one("span")
        if label and value:
            criteria_d[label.get_text(strip=True).lower()] = value.get_text(strip=True)

    experience = criteria_d.get("seniority level", le.get("experience"))
    type_hints = criteria_d.get("employment type", "") + " " + title + " " + le.get("work_type")
    mode_hints = (criteria_d.get("job function", "") + " " + loc_raw
                  + " " + raw_desc[:500] + " " + le.get("work_mode"))

    return _Job(
        title=title, company=company, location=loc_raw,
        url=r.detail_url, description=raw_desc, skills=skills,
        posted_at=posted_at, experience=experience,
        work_type=normalise_work_type(type_hints),
        work_mode=normalise_work_mode(mode_hints),
        source="LinkedIn",
    )


# ═══════════════════════════════════════════════════════════════════════════════
#  DISPATCH + QUALITY PIPELINE
# ═══════════════════════════════════════════════════════════════════════════════

_PARSERS = {
    "LinkedIn": _parse_linkedin,
}

_REQUIRED    = {"title", "company", "url"}
_MAX_MISSING = 4


def _quality_ok(job: _Job) -> bool:
    d = asdict(job)
    for f in _REQUIRED:
        if not d[f] or d[f] == "N/A":
            return False
    optional = {k: v for k, v in d.items()
                if k not in _REQUIRED and k not in ("skills", "source", "work_mode", "embedding")}
    missing  = sum(1 for v in optional.values() if not v or v == "N/A")
    return missing <= _MAX_MISSING


def _dedup(jobs: list[_Job]) -> list[_Job]:
    seen, out = set(), []
    for j in jobs:
        key = (j.title.lower().strip(), j.company.lower().strip(), j.source)
        if key not in seen:
            seen.add(key)
            out.append(j)
    return out


def _to_db_dict(job: _Job, model) -> dict:
    description = _build_description(job.description, job.work_mode, job.source)
    embed_text  = f"{job.title} {job.company} {description} {job.location} {job.skills}"
    return {
        "title":       job.title,
        "company":     job.company,
        "location":    job.location if job.location not in ("N/A", "") else "Worldwide",
        "url":         job.url,
        "posted_at":   _parse_date(job.posted_at),
        "experience":  job.experience if job.experience != "N/A" else None,
        "type":        job.work_type,
        "embedding":   get_embedding(text=embed_text, model=model),
        "description": description,
        "skills":      job.skills,
    }


# ═══════════════════════════════════════════════════════════════════════════════
#  PUBLIC API
# ═══════════════════════════════════════════════════════════════════════════════

def scrape_all(crawl_results, model) -> list[dict]:
    """
    Parse a list of CrawlResult objects (from crawler.crawl_all) and return
    a list of dicts ready to be passed to Database.insert_job(conn, cursor, jobs).

    Each dict has keys:
        title, company, location, url, posted_at, experience,
        type, embedding, description, skills
    """
    jobs:    list[_Job] = []
    dropped: dict       = {}

    for r in crawl_results:
        parser = _PARSERS.get(r.source)
        if not parser:
            log.warning("No parser for source: %s (only LinkedIn is supported)", r.source)
            continue
        try:
            job = parser(r)
            if job is None:
                dropped[r.source] = dropped.get(r.source, 0) + 1
                continue
            if not _quality_ok(job):
                dropped[r.source] = dropped.get(r.source, 0) + 1
                log.debug("Quality rejected [%s]: %r / %r", r.source, job.title, job.company)
                continue
            jobs.append(job)
        except Exception as exc:
            log.error("[%s] parse error: %s", r.source, exc, exc_info=True)
            dropped[r.source] = dropped.get(r.source, 0) + 1

    jobs = _dedup(jobs)

    if jobs:
        log.info("=== Scrape complete: %d jobs (dropped: %s) ===",
                 len(jobs), dropped or "none")

    return [_to_db_dict(j, model) for j in jobs]