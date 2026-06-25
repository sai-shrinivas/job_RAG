from django.shortcuts import render
from django.http import HttpResponse

# Lazy-load the service so Django can start even without the DB/model ready
_service = None

def get_service():
    global _service
    if _service is None:
        from .services.rag_service import job_suggest
        _service = job_suggest()
    return _service


def home(request):
    result = None
    error = None

    if request.method == "POST":
        action = request.POST.get("action", "").strip()

        keyword = request.POST.get("key", "")
        location = request.POST.get("loc", "")
        pgs = request.POST.get("pgs", "")
        resume_file = request.FILES.get("resume")
        query = request.POST.get("query", "")

        if not action:
            error = "No action selected. Please choose a mode and try again."
        else:
            try:
                service = get_service()
                if action == "scrape":
                    result = service.scrape(keyword, location, pgs)
                elif action == "suggest":
                    if not resume_file:
                        error = "Please upload a resume PDF to use the Suggest feature."
                    else:
                        result = service.suggest(resume_file, query)
                elif action == "both":
                    if not resume_file:
                        error = "Please upload a resume PDF to use Scrape & Suggest."
                    else:
                        result = service.scrape_and_suggest(keyword, location, pgs, resume_file, query)
                else:
                    error = f"Unknown action: {action}"
            except Exception as e:
                error = f"An error occurred: {e}"

    return render(
        request,
        "chat/chat.html",
        {"result": result, "error": error}
    )


def chat_page(request):
    return render(request, 'chat/chat.html')
