"""Application service for the Django job recommendation interface."""
import os
from functools import cached_property

import psycopg
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer

from ..backend.Database import create_table
from ..backend.main import EMBEDDING_MODEL, run_scraper, run_suggest

load_dotenv()


class JobSuggestService:
    def __init__(self):
        self.conn = psycopg.connect(
            host=os.getenv("HOST"),
            user=os.getenv("USER"),
            password=os.getenv("PASSWORD"),
            port=os.getenv("PORT", "5432"),
            dbname=os.getenv("DB_NAME"),
            connect_timeout=10,
        )
        self.model = SentenceTransformer(EMBEDDING_MODEL)
        with self.conn.cursor() as cursor:
            create_table(self.conn, cursor)

    def scrape(self, keyword="", location="", pages=2):
        with self.conn.cursor() as cursor:
            return run_scraper(self.conn, cursor, self.model, keyword, location, pages)

    def suggest(self, resume_file, query=""):
        with self.conn.cursor() as cursor:
            return run_suggest(self.conn, cursor, self.model, resume_file, query)

    def scrape_and_suggest(self, keyword, location, pages, resume_file, query=""):
        scrape_message = self.scrape(keyword, location, pages)
        if scrape_message.startswith("No supported"):
            return scrape_message + "\nNo new jobs were saved, so recommendations use existing database records."
        return self.suggest(resume_file, query)

    def close(self):
        if not self.conn.closed:
            self.conn.close()
