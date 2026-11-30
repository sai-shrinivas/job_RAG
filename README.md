# Job Suggest — RAG-powered job recommendations

A Django application that collects job listings, stores them in PostgreSQL with pgvector embeddings, extracts candidate information from a PDF resume, retrieves relevant jobs, and asks an Ollama model to rank the results.

## Features

- **Scrape & Save:** search supported job boards and store parsed listings.
- **Scrape & Suggest:** scrape listings, then recommend jobs for an uploaded resume.
- **Suggest Only:** retrieve from existing saved listings using an uploaded resume.
- Semantic retrieval using Sentence Transformers and pgvector.
- Hybrid retrieval using vector similarity and PostgreSQL full-text search, combined with Reciprocal Rank Fusion (RRF).

## Architecture

- Django: simple server-rendered web interface.
- PostgreSQL + pgvector: job storage and vector retrieval.
- Sentence Transformers: 384-dimensional multilingual embeddings.
- Ollama: resume structuring and final recommendation generation.
- Playwright, Requests and BeautifulSoup: job-board crawling and parsing.

## Requirements

- Python 3.10+
- PostgreSQL with the pgvector extension installed.
- Ollama reachable from the machine running Django.
- Playwright browser binaries for the crawler: run `playwright install chromium`.
- Poppler and Tesseract are optional system dependencies for scanned-PDF OCR.

## Setup

1. Create and activate a virtual environment.
2. Install packages:

   ```bash
   pip install -r requirements.txt
   playwright install chromium
   ```

3. Create a PostgreSQL database and ensure the PostgreSQL user can enable/use pgvector.
4. Copy `.env.example` to `.env` in the repository root and set the PostgreSQL connection values, Django secret, and allowed hosts.
5. Ensure the configured Ollama model is available. The default is `qwen3-coder:480b-cloud`; change `OLLAMA_MODEL` to a model installed and accessible in your Ollama environment.
6. Start the application from the `job_suggest` directory:

   ```bash
   python manage.py migrate
   python manage.py runserver
   ```

7. Open http://127.0.0.1:8000.

The job pipeline connects directly to PostgreSQL using `HOST`, `USER`, `PASSWORD`, `PORT`, and `DB_NAME`. Django's own session/admin database remains SQLite by default.

## Usage

- Select **Scrape & Save** to collect jobs.
- Select **Scrape & Suggest** to collect jobs and rank them against a PDF resume.
- Select **Suggest Only** to use jobs already in the database.
- Optionally provide a preference query such as "prefer remote roles in Chennai".

The current parser registry only saves sources for which a parser exists. A crawler returning raw results does not guarantee that those results are parsed or stored.

## Security notes

- Never commit `.env`, database files, resume files, or generated dumps.
- Set `DJANGO_DEBUG=false` and a strong `DJANGO_SECRET_KEY` outside local development.
- Rotate any credentials that were previously committed to a public repository.
- Restrict `DJANGO_ALLOWED_HOSTS` to the domains used by your deployment.

## Known limitations

- Job-board HTML and APIs change frequently; scraper selectors may need maintenance.
- The current parser registry includes LinkedIn only. Other crawler sources are ignored until matching parsers are implemented.
- Scraping may be blocked or rate-limited by external job boards.
- Resume OCR requires Poppler and Tesseract to be installed separately.
- Long scraping and LLM requests run synchronously in the web request and may time out on hosted deployments; a background task queue is recommended for production.
- The application has not been verified against your live PostgreSQL/Ollama environment by this repository update.
