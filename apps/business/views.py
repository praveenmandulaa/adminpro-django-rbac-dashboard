from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db import transaction, IntegrityError
from django.db.models import Q
from django.db.models.deletion import ProtectedError
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_http_methods, require_safe, require_POST
from .models import Department, Employee, Project
from .forms import DepartmentForm, EmployeeForm, ProjectForm, AssignmentForm
MODULES={'departments':(Department,DepartmentForm,['name','code']), 'employees':(Employee,EmployeeForm,['name','email','designation']), 'projects':(Project,ProjectForm,['name','description'])}
def allowed(user, model, action):
    return user.is_authenticated and user.is_active and (not user.is_superuser or user.is_super_admin) and user.has_perm(f'business.{action}_{model._meta.model_name}')
def check(user,model,action):
    if not allowed(user,model,action): raise PermissionDenied

def module_info(key):
    if key not in MODULES:
        from django.http import Http404
        raise Http404
    return MODULES[key]
@login_required
@require_safe
def listing(request,key):
    model,_,fields=module_info(key); check(request.user,model,'view')
    qs=model.objects.select_related('department') if model is Employee else model.objects.all(); q=request.GET.get('q','').strip()[:100]; status=request.GET.get('status',''); sort=request.GET.get('sort','name')
    if q:
        condition=Q()
        for field in fields: condition |= Q(**{field+'__icontains':q})
        qs=qs.filter(condition)
    if model is Project and status in ['planned','active','completed']: qs=qs.filter(status=status)
    elif model is not Project and status in ['active','inactive']: qs=qs.filter(is_active=status=='active')
    sort=sort if sort in ['name','-name','id','-id'] else 'name'
    page=Paginator(qs.order_by(sort,'pk'),10).get_page(request.GET.get('page'))
    return render(request,'business/list.html',dict(page_title=key.title(),key=key,page_obj=page,q=q,status=status,sort=sort,project=model is Project,can_add=allowed(request.user,model,'add'),can_change=allowed(request.user,model,'change'),can_delete=allowed(request.user,model,'delete'),can_assign=model is Project and allowed(request.user,model,'change') and allowed(request.user,Employee,'view')))
@login_required
@require_http_methods(['GET','POST'])
def edit(request,key,pk=None):
    model,form_class,_=module_info(key); check(request.user,model,'view'); check(request.user,model,'change' if pk else 'add')
    if model is Employee: check(request.user,Department,'view')
    obj=get_object_or_404(model,pk=pk) if pk else None
    form=form_class(request.POST if request.method=='POST' else None,instance=obj)
    if request.method=='POST' and form.is_valid():
        try:
            with transaction.atomic(): form.save()
        except IntegrityError: form.add_error(None,'A conflicting record exists or a database constraint was violated.')
        else: messages.success(request,'Record saved.'); return redirect('business:list',key=key)
    return render(request,'business/form.html',dict(page_title=('Edit ' if pk else 'Create ')+model._meta.verbose_name,key=key,form=form))
@login_required
@require_http_methods(['GET','POST'])
def delete(request,key,pk):
    model,_,_=module_info(key); check(request.user,model,'view'); check(request.user,model,'delete'); obj=get_object_or_404(model,pk=pk)
    if request.method=='POST':
        try:
            with transaction.atomic(): obj.delete()
        except (ProtectedError,IntegrityError): messages.error(request,'Record is referenced by other records.')
        else: messages.success(request,'Record deleted.')
        return redirect('business:list',key=key)
    return render(request,'business/delete.html',dict(page_title='Confirm deletion',key=key,obj=obj))
@login_required
@require_http_methods(['GET','POST'])
@transaction.atomic
def assign(request,pk):
    for model,action in [(Project,'view'),(Project,'change'),(Employee,'view')]: check(request.user,model,action)
    project=get_object_or_404(Project.objects.select_for_update(),pk=pk)
    form=AssignmentForm(request.POST if request.method=='POST' else None,initial={'employees':project.employees.all()})
    if request.method=='POST' and form.is_valid():
        project.employees.set(form.cleaned_data['employees']); messages.success(request,'Assignments saved.'); return redirect('business:list',key='projects')
    return render(request,'business/form.html',dict(page_title='Assign employees',key='projects',form=form))

# Phase 13 employee eager loading
