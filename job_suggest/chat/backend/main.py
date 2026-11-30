"""Entry points for the job scraping and recommendation pipeline."""
import asyncio
import os
import tempfile
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer

from .Compare import dict_to_text, get_similar
from .Database import create_table, insert_job
from .Extract import extract_return
from .LLM import generate_content
from .Scrapper import scrape_all
from .Text_embedding import get_embedding
from .crawler import crawl_all

load_dotenv()
EMBEDDING_MODEL = "paraphrase-multilingual-MiniLM-L12-v2"


def run_scraper(conn, cursor, model, key="", loc="", pgs=2):
    """Crawl configured job boards and save parsed jobs."""
    keyword = (key or "").strip() or "Jobs"
    location = (loc or "").strip() or "India"
    try:
        pages = max(1, min(int(pgs or 2), 10))
    except (TypeError, ValueError):
        pages = 2

    raw = asyncio.run(crawl_all(keyword=keyword, location=location, pages=pages))
    jobs = scrape_all(raw, model=model)
    if not jobs:
        return "No supported, valid job listings were collected. Some job boards may block automated requests; currently only sources with a parser are saved."
    if not insert_job(conn=conn, cursor=cursor, job_details=jobs):
        raise RuntimeError("Could not save scraped jobs. Check the database logs.")
    return f"Successfully saved {len(jobs)} parsed job(s)."


def run_suggest(conn, cursor, model, resume_path, query=None, save_dump=True):
    """Extract a resume, retrieve matching jobs, and ask the LLM to rank them."""
    cleanup_path = None
    if hasattr(resume_path, "chunks"):
        suffix = Path(getattr(resume_path, "name", "resume.pdf")).suffix or ".pdf"
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            for chunk in resume_path.chunks():
                tmp.write(chunk)
            path = tmp.name
        cleanup_path = path
    else:
        path = str(resume_path)

    try:
        resume_dict = extract_return(path=path)
    finally:
        if cleanup_path:
            try:
                os.remove(cleanup_path)
            except OSError:
                pass

    if not resume_dict:
        raise ValueError("Resume extraction failed. Ensure the PDF contains readable text and the configured Ollama model is available.")

    resume = dict_to_text(resume_dict)
    if not resume.strip():
        raise ValueError("No usable resume information was extracted.")
    embedding = get_embedding(text=resume, model=model)
    result = get_similar(
        conn=conn,
        cursor=cursor,
        ext_emb=embedding,
        resume_text=resume,
        dump_dir="similar_jobs_dumps" if save_dump else None,
    )
    if result == "No results found":
        return "No jobs are stored yet. Run Scrape & Save first."
    similar_text, _ranked = result
    return generate_content(resume=resume, similar=similar_text, query=(query or "").strip() or None)


def main():
    """Optional command-line entry point."""
    load_dotenv()
    conn = psycopg.connect(
        host=os.getenv("HOST"), user=os.getenv("USER"),
        password=os.getenv("PASSWORD"), port=os.getenv("PORT", "5432"),
        dbname=os.getenv("DB_NAME"),
    )
    try:
        with conn.cursor() as cursor:
            model = SentenceTransformer(EMBEDDING_MODEL)
            create_table(conn, cursor)
            while True:
                print("\n1. Scrape and save\n2. Scrape and suggest\n3. Suggest\n4. Exit")
                choice = input("Choose: ").strip()
                if choice == "4":
                    break
                if choice not in {"1", "2", "3"}:
                    print("Choose 1, 2, 3, or 4.")
                    continue
                keyword = location = ""
                pages = "2"
                resume = None
                query = ""
                if choice in {"1", "2"}:
                    keyword = input("Keyword [Jobs]: ")
                    location = input("Location [India]: ")
                    pages = input("Pages [2]: ") or "2"
                if choice in {"2", "3"}:
                    resume = input("Resume PDF path: ").strip()
                    query = input("Additional preference (optional): ")
                if choice in {"1", "2"}:
                    print(run_scraper(conn, cursor, model, keyword, location, pages))
                if choice in {"2", "3"}:
                    print(run_suggest(conn, cursor, model, resume, query))
    finally:
        conn.close()


if __name__ == "__main__":
    main()
