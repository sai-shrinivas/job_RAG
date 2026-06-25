# import os
# from dotenv import load_dotenv
# from google import genai

# load_dotenv()

# client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
# # for m in client.models.list():
# #         print(m.name)

from ollama import chat
import json
import re

def extract_details(text: str) -> dict:
    """Extract structured resume details using the local LLM."""
    if not text or not text.strip():
        raise ValueError("Resume text is empty")

    prompt = f"""
    Extract structured JSON from the resume.

    Fields:
        - name
        - email
        - phone number
        - country
        - skills
        - experience
        - projects
        - education qualifications
        - certifications
        - languages known
        - job preferences

    Rules:
        - Do NOT hallucinate
        - Use null if missing
        - Return ONLY valid JSON
        - Use array for multiple values like skills, experience, etc.

    Resume:
    {text}
    """

    

    # response=client.models.generate_content(
    #     model="gemini-3.5-flash",
    #     contents=prompt,
    #     config={
    #         "response_mime_type": "application/json"
    #     }
    # )
    # return response.parsed

    response = chat(
        model="qwen3-coder:480b-cloud", # or qwen2.5:3b
        messages=[{"role": "user", "content": prompt}]
    )
    raw = response.message.content
    raw = raw.replace("```json","").replace("```","")

    # Bug fix: use greedy match with re.DOTALL to capture full nested JSON object
    match = re.search(r'\{.*\}', raw, re.DOTALL)
    if not match:
        return None

    try:
        return json.loads(match.group())
    except json.JSONDecodeError:
        return None



def generate_content(resume: str, similar: str, query: str = None) -> str:
    if query:
        extra = f"\nAnswer the following query : {query}\n alonng with the following: "
    else:
        extra = ""

    # Prompt is now always defined regardless of query presence
    prompt = f"""
You are a strict job ranking engine.

Your task is to select and rank the best matching jobs for a candidate. (Top 5 similar jobs)

You MUST follow all rules exactly. No exceptions.

---

## INPUT

Candidate Resume:
{resume}

Retrieved Jobs (may contain duplicates or similar entries):
{similar}

Extra Context (high priority... Answer this without fail, if present):
{extra}

---

## STEP 1: NORMALIZATION (VERY IMPORTANT)
- Treat jobs with the same job_url as identical.
- If job_url is missing, treat jobs with same (Title + Company Name) as identical.
- Remove duplicates internally before ranking.

---

## STEP 2: FILTERING
- Use ONLY the provided jobs.
- Do NOT hallucinate or create new jobs.

---

## STEP 3: SELECTION RULES
- Select EXACTLY 5 UNIQUE jobs.(Top 5 similar jobs)
- Each job must have a unique job_url (or unique Title+Company+Location combination).
- DO NOT repeat or rephrase the same job.
- If fewer than 5 good matches exist, return only those available.

---

## STEP 4: RANKING CRITERIA
Rank based on:
1. Skill match strength (highest priority)
2. Experience level match
3. Domain relevance
4. Location preference (if inferable)
5. Job clarity and completeness

---

## OUTPUT FORMAT (STRICT)

Return the content in the following format:
[
    "rank": ,
    "title": "",
    "company": "",
    "location": "",
    "job_type": "",
    "experience": "",
    "posted_at": "",
    "url": "",
    "description": "",
    "reason": ""
]
and final recommendation
---

## STRICT CONSTRAINTS

- DO NOT repeat any job_id or job_url
- ONLY use provided data
- DO NOT hallucinate
- If url is not there, ignore that and suggest from the remaining

---

Now perform the task. """

    # response=client.models.generate_content(
    #     model="gemini-3.5-flash",
    #     contents= prompt
    # )
    # return response.text

    response = chat(
        model="qwen3-coder:480b-cloud", # or qwen2.5:3b
        messages=[{"role": "user", "content": prompt}]
    )
    return response.message.content