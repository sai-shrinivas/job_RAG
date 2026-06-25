import os
import psycopg
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer

load_dotenv()

from ..backend.Database import create_table
from ..backend.main import run_scraper, run_suggest


class job_suggest:
    def __init__(self):
        self.conn=psycopg.connect(
            host=os.getenv("HOST"),
            user=os.getenv("USER"),
            password=os.getenv("PASSWORD"),
            port=os.getenv("PORT"),
            dbname=os.getenv("DB_NAME")
        )
        self.cursor = self.conn.cursor()

        self.model = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")
        create_table(conn=self.conn, cursor=self.cursor)

    def scrape(self,keyword,location,pgs):
        return run_scraper(
            conn=self.conn,
            cursor=self.cursor,
            model=self.model,
            key=keyword,
            loc=location,
            pgs=pgs
        )
    
    def suggest(self,resume_file,query):
        return run_suggest(
            conn=self.conn,
            cursor=self.cursor,
            model=self.model,
            resume_path=resume_file,
            query=query
        )
    
    def scrape_and_suggest(self,keyword,location,pgs,resume_file,query):
        self.scrape(keyword,location,pgs)
        return self.suggest(resume_file,query)
    
    