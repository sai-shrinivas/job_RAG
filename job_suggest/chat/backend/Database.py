# To store the scrapped data into the database created

def execute_query(conn,cursor,text,params=None):
    cursor.execute(text,params)
    if text.strip().upper().startswith(("INSERT","UPDATE","DELETE","CREATE","DROP","ALTER")):
        conn.commit()

def create_table(conn,cursor):
    execute_query(conn=conn, cursor=cursor,text="CREATE EXTENSION IF NOT EXISTS vector;")
    query="""
        CREATE TABLE IF NOT EXISTS public."Jobs_New"
        (
            id serial NOT NULL,
            title text COLLATE pg_catalog."default" NOT NULL,
            company text COLLATE pg_catalog."default" NOT NULL,
            location text COLLATE pg_catalog."default" NOT NULL DEFAULT 'Worldwide'::text,
            url text COLLATE pg_catalog."default",
            description text COLLATE pg_catalog."default" NOT NULL,
            skills text[] COLLATE pg_catalog."default" NOT NULL,
            posted_at DATE NOT NULL,
            experience text COLLATE pg_catalog."default",
            type text COLLATE pg_catalog."default",
            embedding vector(384) NOT NULL,
            CONSTRAINT "Jobs_New_pkey" PRIMARY KEY (id)
        );
    """
    execute_query(conn=conn, cursor=cursor,text=query)
    create_index(cursor=cursor,conn=conn)
    create_trigger(conn=conn,cursor=cursor)


def create_index(conn,cursor):
    query='''
        CREATE INDEX IF NOT EXISTS jobs_embedding_idx ON public."Jobs_New" USING hnsw(embedding vector_cosine_ops);

        CREATE INDEX IF NOT EXISTS dedupe_idx_new
        ON public."Jobs_New"(
            lower(title),
            lower(company),
            lower(location),
            posted_at
        );
    '''
    execute_query(conn=conn, cursor=cursor, text=query)

def create_trigger(conn,cursor):
    query='''
        CREATE OR REPLACE FUNCTION prevent_duplicate_jobs_new()
        RETURNS TRIGGER AS 
        $$
        BEGIN
            IF EXISTS(
                SELECT 1 
                FROM public."Jobs_New"
                WHERE lower(trim(title))= lower(trim(NEW.title))
                AND lower(trim(company))= lower(trim(NEW.company))
                AND lower(trim(location))=lower(trim(NEW.location))
                AND posted_at=NEW.posted_at

            )THEN
                RETURN NULL;
            END IF;

            RETURN NEW;
        END;
        $$
        LANGUAGE PLPGSQL;

        DROP TRIGGER IF EXISTS job_dedupe_trigger_new
        ON public."Jobs_New";

        CREATE TRIGGER job_dedupe_trigger_new
        BEFORE INSERT on public."Jobs_New"
        FOR EACH ROW
        EXECUTE FUNCTION prevent_duplicate_jobs_new();
    '''
    execute_query(conn=conn, cursor=cursor,text=query)

def insert_job(conn, cursor, job_details):
    query = """
        INSERT INTO public."Jobs_New" 
            (title, company, location, url, posted_at, experience, type, embedding, description, skills)
        VALUES 
            (%s, %s, %s, %s, %s, %s, %s, %s::vector, %s, %s)
    """

    try:
        for job in job_details:
            params = (
                job.get('title'),
                job.get('company'),
                job.get('location'),
                job.get('url'),
                job.get('posted_at'),
                job.get('experience'),
                job.get('type'),
                job.get('embedding'),
                job.get('description'),
                job.get('skills'),
            )
            cursor.execute(query, params)
        conn.commit()
        return True

    except Exception as e:
        conn.rollback()
        print("Insert failed:", e)
        return False
    