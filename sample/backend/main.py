"""main.py — Job recommendation pipeline entry point."""

import asyncio
import psycopg
from sentence_transformers import SentenceTransformer  # type: ignore
import os
from dotenv import load_dotenv

from Database import insert_job, create_table
from Extract import extract_return
from Text_embedding import get_embedding
from Compare import dict_to_text, get_similar
from LLM import generate_content
from crawler import crawl_all
from Scrapper import scrape_all

load_dotenv()

def run_scraper(conn, cursor, model) -> None:
    """Crawl job boards and insert fresh listings into the DB."""
    # keyword=input("Keyword: ('Jobs')").strip() or "Jobs"
    # location=input("Location: ('India')").strip() or "India"
    # pages=input("Pages: (2)").strip()
    keyword  = input("Search keyword (default 'Jobs'): ").strip() or "Jobs"
    location = input("Location (default 'India'): ").strip() or "India"
    pages    = input("Pages per site (default 2): ").strip()
    pages = int(pages) if pages.isdigit() else 2

    print(f"\n[+] Crawling job boards (keyword={keyword!r}, location={location!r}, pages={pages}) ...")
    raw = asyncio.run(crawl_all(keyword=keyword, location=location, pages=pages))
    jobs = scrape_all(raw, model=model)
    
    if jobs:
        ok = insert_job(conn=conn, cursor=cursor, job_details=jobs)
        print(f"\n[✓] Successfully inserted {len(jobs)} jobs into the database." if ok else "\n[x] Insert failed — check logs.")
    else:
        print("\n[-] No valid jobs found after scraping. Sites might have blocked the request or selectors need updating.")



def run_suggest(conn, cursor, model,save_dump= True) -> None:
    """Extract resume, query DB, and suggest jobs via LLM."""
    path = input("\nEnter Resume PDF Path: ").strip()
    DEFAULT_DUMP_DIR = "similar_jobs_dumps"
    # path=input("Enter Resume path: ").strip()
    resume_dict = extract_return(path=path)

    if not resume_dict:
        print("\n[!] ERROR: Could not extract resume details. Check the PDF and try again.")

    resume = dict_to_text(resume_dict)
    ext_emb = get_embedding(text=resume, model=model)
    
    print("\n[+] Finding matching jobs in database...")
    similar_rows_str = get_similar(conn=conn, cursor=cursor, ext_emb=ext_emb, resume_text=resume)

    if similar_rows_str == "No results found":
        print("\n[-] No jobs found in the database. Please run 'Scrape and save' first.")

    dump_dir = DEFAULT_DUMP_DIR if save_dump else None
    similar_str, ranked = get_similar(
        conn=conn,
        cursor=cursor,
        ext_emb=ext_emb,
        resume_text=resume,
        dump_dir=dump_dir,
    )

    query = input("Enter an additional query/preference (press Enter to skip): ").strip() or None
    
    # query=query.strip() or None

    # print("\n[+] Generating tailored suggestions...")
    answer = generate_content(resume=resume, similar=similar_rows_str, query=query)
    
    print("\n" + "="*60)
    print(" YOUR JOB SUGGESTIONS")
    print("="*60)
    print(answer)
    print("="*60)


def main() -> None:
    # 1. Initialize Connections & Models
    try:
        conn = psycopg.connect(
            host=os.getenv("HOST"),
            user=os.getenv("USER"),
            password=os.getenv("PASSWORD"),
            port=os.getenv("PORT"),
            dbname=os.getenv("DB_NAME")
        )
        cursor = conn.cursor()
    except Exception as e:
        print(f"[!] Database connection failed: {e}")
        return

    print("Loading embedding model (this might take a moment)...")
    model = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")

    create_table(conn=conn, cursor=cursor)

    # 2. Interactive Menu
    while True:
        print("\n" + "-"*30)
        print(" JOB SUGGESTER PIPELINE")
        print("-"*30)
        print("1. Scrape and save")
        print("2. Scrape and suggest")
        print("3. Suggest")
        print("4. Exit")
        
        choice = input("\nEnter your choice (1/2/3/4): ").strip()

        if choice == "1":
            # MODE 1: Just scrape and populate DB
            run_scraper(conn, cursor, model)

        elif choice == "2":
            # MODE 2: Scrape new jobs, then run suggestion pipeline
            run_scraper(conn, cursor, model)
            run_suggest(conn, cursor, model)

        elif choice == "3":
            # MODE 3: Suggest using only existing DB records
            run_suggest(conn, cursor, model)

        elif choice == "4":
            print("Exiting...")
            break
        else:
            print("[!] Invalid choice. Please select 1, 2, 3, or 4.")

    cursor.close()
    conn.close()

if __name__ == "__main__":
    main()