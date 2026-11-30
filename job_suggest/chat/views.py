from django.shortcuts import render
from django.views.decorators.http import require_http_methods

_service = None


def get_service():
    global _service
    if _service is None or _service.conn.closed:
        from .services.rag_service import JobSuggestService
        _service = JobSuggestService()
    return _service


@require_http_methods(["GET", "POST"])
def home(request):
    context = {"result": None, "error": None}
    if request.method == "POST":
        action = request.POST.get("action", "").strip()
        keyword = request.POST.get("key", "").strip()
        location = request.POST.get("loc", "").strip()
        pages = request.POST.get("pgs", "2").strip() or "2"
        resume = request.FILES.get("resume")
        query = request.POST.get("query", "").strip()

        if action not in {"scrape", "suggest", "both"}:
            context["error"] = "Choose one of the available actions."
        elif action in {"suggest", "both"} and not resume:
            context["error"] = "Upload your resume as a PDF to get recommendations."
        elif resume and (not resume.name.lower().endswith(".pdf") or resume.size > 10 * 1024 * 1024):
            context["error"] = "Resume must be a PDF file smaller than 10 MB."
        elif action in {"scrape", "both"} and (not pages.isdigit() or not 1 <= int(pages) <= 10):
            context["error"] = "Pages to scrape must be between 1 and 10."
        else:
            try:
                service = get_service()
                if action == "scrape":
                    context["result"] = service.scrape(keyword, location, pages)
                elif action == "suggest":
                    context["result"] = service.suggest(resume, query)
                else:
                    context["result"] = service.scrape_and_suggest(keyword, location, pages, resume, query)
            except Exception as exc:
                context["error"] = f"Request failed: {exc}"

        context["selected_mode"] = action
        context["keyword"] = keyword
        context["location"] = location
        context["pages"] = pages
        context["query"] = query
    return render(request, "chat/chat.html", context)
