from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.http import require_POST, require_safe
from .models import Notification

def owned(user): return Notification.objects.filter(recipient=user)

def summary(user):
    qs=owned(user)
    return {'unread':qs.filter(read_at__isnull=True).count(),'items':list(qs.values('id','title','kind','priority','read_at','created_at')[:5])}

@login_required
@require_safe
def index(request):
    qs=owned(request.user)
    unread=request.GET.get('unread')=='1'
    if unread: qs=qs.filter(read_at__isnull=True)
    return render(request,'notifications/index.html',{'page_title':'Notifications','page_obj':Paginator(qs,20).get_page(request.GET.get('page')),'unread':unread})

@login_required
@require_safe
def feed(request): return JsonResponse(summary(request.user))

@login_required
@require_POST
def state(request, pk):
    item=get_object_or_404(owned(request.user),pk=pk)
    item.read_at=None if request.POST.get('state')=='unread' else timezone.now()
    item.save(update_fields=['read_at'])
    return redirect('notifications:index')

@login_required
@require_POST
def all_read(request):
    owned(request.user).filter(read_at__isnull=True).update(read_at=timezone.now())
    return redirect('notifications:index')
