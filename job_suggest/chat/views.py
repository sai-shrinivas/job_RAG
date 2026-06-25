from django.shortcuts import render
from .services.rag_service import job_suggest

# Create your views here.

service=job_suggest()

def home(request):
    print(request.method)
    result=None
    if request.method=="POST":
        action=request.POST.get("action")

        keyword=request.POST.get("key")
        location=request.POST.get("loc")
        pgs=request.POST.get("pgs")

        resume_file=request.FILES.get("resume")
        query=request.POST.get("query")

        if action=="scrape":
            result=service.scrape(keyword,location,pgs)
        
        elif action=="suggest":
            result=service.suggest(resume_file,query)
        
        elif action=="both":
            result=service.scrape_and_suggest(keyword,location,pgs,resume_file,query)
    
    return render(
        request,
        "chat/chat.html",
        {"result": result}
    )


def chat_page(request):
    return render(request,'chat/chat.html')
