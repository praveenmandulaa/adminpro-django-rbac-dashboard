from django.contrib import messages
from django.contrib.auth.models import Group
from django.core.paginator import Paginator
from django.db import transaction, IntegrityError
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_safe, require_POST, require_http_methods
from .decorators import superadmin_required, permission_required
from .models import User
from .role_forms import RoleForm, AssignmentForm
from .role_services import SYSTEM, custom_roles, assign_roles, delete_role, REPORT_PERMISSION

@superadmin_required
@require_safe
def role_list(request):
    q = request.GET.get('q','').strip()[:100]
    groups = Group.objects.filter(name__in=SYSTEM) | custom_roles()
    page = Paginator(groups.filter(name__icontains=q).order_by('name'), 10).get_page(request.GET.get('page'))
    return render(request,'accounts/roles/list.html',dict(page_title='Roles & Permissions',page_obj=page,q=q,system=SYSTEM))

@superadmin_required
@require_http_methods(['GET','POST'])
@transaction.atomic
def role_edit(request, pk=None):
    group = get_object_or_404(custom_roles().select_for_update(),pk=pk) if pk else None
    form = RoleForm(request.POST if request.method=='POST' else None,group=group)
    if request.method=='POST' and form.is_valid():
        try:
            with transaction.atomic():
                if group is None:
                    group = Group.objects.create(name=form.cleaned_data['name'])
                else:
                    group.name = form.cleaned_data['name']; group.save(update_fields=['name'])
                group.permissions.set(form.cleaned_data['permissions'])
        except IntegrityError:
            form.add_error('name','Role name already exists.')
        else:
            messages.success(request,'Role saved.'); return redirect('accounts:role_list')
    return render(request,'accounts/roles/form.html',dict(page_title='Edit role' if pk else 'Create role',form=form))

@superadmin_required
@require_POST
def role_delete(request,pk):
    get_object_or_404(custom_roles(),pk=pk)
    if delete_role(request.user,pk): messages.success(request,'Role deleted.')
    else: messages.error(request,'Remove all assignments before deleting this role.')
    return redirect('accounts:role_list')

@superadmin_required
@require_http_methods(['GET','POST'])
def role_assign(request,pk):
    account = get_object_or_404(User,pk=pk,role__in=['USER','ADMIN'],is_staff=False,is_superuser=False)
    form = AssignmentForm(request.POST if request.method=='POST' else None,account=account)
    if request.method=='POST' and form.is_valid():
        assign_roles(request.user,pk,list(form.cleaned_data['roles'].values_list('pk',flat=True)))
        messages.success(request,'Custom roles updated.'); return redirect('accounts:user_detail',pk=pk)
    return render(request,'accounts/roles/form.html',dict(page_title=f'Assign roles — {account.username}',form=form))

@permission_required(REPORT_PERMISSION)
@require_safe
def workspace_report(request):
    return render(request,'accounts/roles/report.html',{'page_title':'Workspace Report'})
