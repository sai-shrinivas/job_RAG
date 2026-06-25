"""Compare.py — Retrieve similar jobs and re-rank with Reciprocal Rank Fusion (RRF)."""

import os
from datetime import datetime
from Database import execute_query


def dict_to_text(data: dict) -> str:
    """Convert resume dict to a plain-text blob for embedding."""

    if not data:
        return ""

    try:
        sections = []
        skip_keys = {"name", "email", "phone", "phone number","phonenumber", "ph no"}

        def clean_list(values):
            cleaned = []
            for v in values:
                if isinstance(v, dict):
                    cleaned.append(" | ".join(f"{k}: {v[k]}" for k in v if v[k]))
                else:
                    cleaned.append(str(v))
            return " | ".join(cleaned)

        for key, value in data.items():
            if key.lower() in skip_keys:
                continue
            if value is None:
                continue

            key_clean = key.replace("_", " ").upper()

            if isinstance(value, list):
                value_text = clean_list(value)
            elif isinstance(value, dict):
                value_text = " | ".join(f"{k}: {v}" for k, v in value.items() if v)
            else:
                value_text = str(value)

            sections.append(f"{key_clean}: {value_text}")

        return "\n".join(sections)

    except Exception as e:
        print(f"Error in dict_to_text: {e}")
        return ""  


def sql_to_str(row, rrf_score: float = None) -> str:
    """Format a DB row as a string. """
    
    similarity = row[9]
    sim_str = f"{similarity:.4f}" if similarity is not None else "N/A"

    score_line = f"        RRF Score   : {rrf_score:.6f}\n" if rrf_score is not None else ""

    return f"""
        Title       : {row[0]}
        Company     : {row[1]}
        Location    : {row[2]}
        URL         : {row[3]}
        Posted At   : {row[4]}
        Experience  : {row[5]}
        Type        : {row[6]}
        Description : {row[7]}
        Skills      : {row[8]}
        Similarity  : {sim_str}
{score_line}        {'-' * 60}
    """.strip()


def dump_similar_to_file(
    ranked: list[tuple],
    resume_text: str,
    output_dir: str = ".",
    filename: str = None,
) -> str:
    """Write the ranked similar-job results to a timestamped text file.

    Args:
        ranked:      List of (row, rrf_score) tuples from _rrf_merge / get_similar.
        resume_text: The plain-text resume used as the query (written as header).
        output_dir:  Directory in which to create the file (created if absent).
        filename:    Override the auto-generated filename if supplied.

    Returns:
        Absolute path of the written file.
    """
    os.makedirs(output_dir, exist_ok=True)

    ts       = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = filename or f"similar_jobs_{ts}.txt"
    path     = os.path.join(output_dir, filename)

    divider  = "=" * 70

    with open(path, "w", encoding="utf-8") as f:
        # ── Header ────────────────────────────────────────────────────────────
        f.write(f"{divider}\n")
        f.write(f"  SIMILAR JOBS RETRIEVED FROM DATABASE\n")
        f.write(f"  Generated : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"  Total     : {len(ranked)} result(s)\n")
        f.write(f"{divider}\n\n")


        # ── Individual results ────────────────────────────────────────────────
        for idx, (row, rrf_score) in enumerate(ranked, start=1):
            similarity = row[9]
            sim_str    = f"{similarity:.4f}" if similarity is not None else "N/A"

            f.write(f"RESULT #{idx}\n")
            f.write(f"  Title       : {row[0]}\n")
            f.write(f"  Company     : {row[1]}\n")
            f.write(f"  Location    : {row[2]}\n")
            f.write(f"  URL         : {row[3]}\n")
            f.write(f"  Posted At   : {row[4]}\n")
            f.write(f"  Experience  : {row[5]}\n")
            f.write(f"  Type        : {row[6]}\n")
            f.write(f"  Similarity  : {sim_str}\n")
            f.write(f"  RRF Score   : {rrf_score:.6f}\n")
            f.write(f"  Skills      : {', '.join(row[8]) if row[8] else 'N/A'}\n")
            f.write(f"\n  Description :\n")
            # Indent each description line for readability
            desc = str(row[7] or "N/A")
            for line in desc.splitlines():
                f.write(f"    {line}\n")
            f.write(f"\n{'-' * 70}\n\n")

        # ── Footer ────────────────────────────────────────────────────────────
        f.write(f"{divider}\n")
        f.write(f"  END OF RESULTS\n")
        f.write(f"{divider}\n")

    return os.path.abspath(path)




# ── Vector similarity retrieval ───────────────────────────────────────────────

def _fetch_by_vector(conn, cursor, ext_emb: list, limit: int = 25) -> list:
    """Retrieve top-N jobs ordered by cosine similarity to the query embedding.

    Returns list of rows (title, company, location, url, posted_at, experience,
    type, description, skills, similarity).
    """
    # ext_emb is already a pgvector-compatible '[x,y,...]' string from get_embedding()
    vec_str = ext_emb

    query = """
    SELECT
        title,
        company,
        location,
        url,
        posted_at,
        experience,
        type,
        description,
        skills,
        (1 - (embedding <=> %s::vector)) AS similarity
    FROM public."Jobs_New"
    ORDER BY embedding <=> %s::vector
    LIMIT %s;
    """
    execute_query(conn=conn, cursor=cursor, text=query, params=(vec_str, vec_str, limit))
    return cursor.fetchall()


def _fetch_by_fulltext(conn, cursor, resume_text: str, limit: int = 25) -> list:
    """Retrieve top-N jobs using PostgreSQL full-text search on title + skills + description."""
    # Build a tsquery from significant words (skip short stop-words)
    words = [w for w in resume_text.split() if len(w) > 3][:30]
    ts_query = " | ".join(words) if words else "developer"

    query = """
    SELECT
        title,
        company,
        location,
        url,
        posted_at,
        experience,
        type,
        description,
        skills,
        ts_rank(
            to_tsvector('english', coalesce(title,'') || ' ' ||
                        coalesce(description,'') || ' ' ||
                        array_to_string(skills, ' ')),
            to_tsquery('english', %s)
        ) AS rank
    FROM public."Jobs_New"
    WHERE to_tsvector('english',
              coalesce(title,'') || ' ' ||
              coalesce(description,'') || ' ' ||
              array_to_string(skills, ' '))
          @@ to_tsquery('english', %s)
    ORDER BY rank DESC
    LIMIT %s;
    """
    try:
        execute_query(conn=conn, cursor=cursor, text=query, params=(ts_query, ts_query, limit))
        return cursor.fetchall()
    except Exception as e:
        print(f"Full-text search failed (non-fatal): {e}")
        conn.rollback()
        return []


# ── Reciprocal Rank Fusion ────────────────────────────────────────────────────

def _rrf_merge(ranked_lists: list[list], k: int = 60, top_n: int = 25) -> list[tuple]:
    """Merge multiple ranked result lists using Reciprocal Rank Fusion.

    RRF score for a document d:  sum_over_lists( 1 / (k + rank(d, list)) )
    Higher score = better combined rank.

    Args:
        ranked_lists: Each element is an ordered list of DB rows.
                      Rank is 1-based (position 0 → rank 1).
        k:            RRF constant (default 60, as in the original paper).
        top_n:        How many merged results to return.

    Returns:
        List of (row, rrf_score) sorted by descending rrf_score.
    """
    scores: dict[str, float] = {}   # keyed by (title, company, posted_at)
    doc_map: dict[str, tuple] = {}  # key → canonical row

    for ranked in ranked_lists:
        for rank_idx, row in enumerate(ranked):
            # Use (title, company, posted_at) as a stable document identity key
            doc_key = (str(row[0]).lower().strip(),
                       str(row[1]).lower().strip(),
                       str(row[4]))
            rrf = 1.0 / (k + rank_idx + 1)
            scores[doc_key] = scores.get(doc_key, 0.0) + rrf
            doc_map.setdefault(doc_key, row)

    merged = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    return [(doc_map[key], score) for key, score in merged[:top_n]]


# ── Public API ────────────────────────────────────────────────────────────────

def get_similar(conn, cursor, ext_emb: list, resume_text: str = "",dump_dir: str=None) -> tuple[str, list[tuple]]:
    """Retrieve and re-rank the top 25 most relevant jobs.

    Pipeline:
      1. Vector search  → top-25 by cosine similarity
      2. Full-text search → top-25 by BM25/ts_rank  (if resume_text provided)
      3. RRF merge      → fuse both ranked lists
      4. Return formatted string of top-25 re-ranked results

    Falls back gracefully to pure vector results if full-text search fails
    or resume_text is empty.
    """
    # 1. Vector retrieval
    vector_rows = _fetch_by_vector(conn, cursor, ext_emb, limit=25)

    if not vector_rows:
        return "No results found"

    # 2. Full-text retrieval (best-effort)
    ft_rows = []
    if resume_text:
        ft_rows = _fetch_by_fulltext(conn, cursor, resume_text, limit=25)

    # 3. RRF merge (or identity if only one list)
    if ft_rows:
        ranked = _rrf_merge([vector_rows, ft_rows], k=60, top_n=25)
    else:
        # Only vector results available — wrap with a dummy RRF score so the
        # rest of the pipeline stays uniform
        ranked = [(row, 1.0 / (60 + i + 1)) for i, row in enumerate(vector_rows)]

    # 4. Format
    #return "\n\n".join(sql_to_str(row, rrf_score=score) for row, score in ranked)
    if dump_dir is not None:
        try:
            out_path = dump_similar_to_file(ranked, resume_text, output_dir=dump_dir)
            print(f"[✓] Similar-jobs dump written → {out_path}")
        except Exception as e:
            print(f"[!] Could not write similar-jobs file: {e}")

    formatted = "\n\n".join(sql_to_str(row, rrf_score=score) for row, score in ranked)
    return formatted, ranked
