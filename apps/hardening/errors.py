from django.shortcuts import render

def bad_request(request, exception): return render(request,'hardening/error.html',{'code':400,'message':'Invalid request.'},status=400)
def not_found(request, exception): return render(request,'hardening/error.html',{'code':404,'message':'Page not found.'},status=404)
def server_error(request): return render(request,'hardening/error.html',{'code':500,'message':'An unexpected error occurred.'},status=500)
