import csv
from django.http import HttpResponse
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import render
from django.views.decorators.http import require_safe
from apps.accounts.decorators import superadmin_required
from .models import AuditLog

@superadmin_required
@require_safe
def index(request):
    qs = AuditLog.objects.all()
    q = request.GET.get('q','')[:100]
    action = request.GET.get('action','')[:32]
    if q: qs = qs.filter(Q(actor__icontains=q)|Q(target__icontains=q)|Q(object_id__icontains=q))
    if action: qs = qs.filter(action=action)
    if request.GET.get('export') == 'csv':
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="audit.csv"'
        writer = csv.writer(response)
        writer.writerow(['Time','Actor ID','Action','Target','Object ID','Status'])
        def safe(v):
            s = str(v or '')
            return "'"+s if s.lstrip().startswith(('=','+','-','@')) or s.startswith(('\t','\r','\n')) else s
        for log in qs[:10000].iterator(): writer.writerow([safe(v) for v in (log.created_at,log.actor,log.action,log.target,log.object_id,log.status)])
        return response
    return render(request,'audit/index.html',{'page_title':'Audit Logs','page_obj':Paginator(qs,25).get_page(request.GET.get('page')),'q':q,'action':action,'total':qs.count()})
