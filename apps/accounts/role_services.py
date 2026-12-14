from django.contrib.auth.models import Group, Permission
from django.core.exceptions import PermissionDenied
from django.db import transaction
from .models import User

SYSTEM = ('USER', 'ADMIN', 'SUPERADMIN')
PREFIX = 'CUSTOM:'
# Only explicitly approved business permissions can be delegated.
# Future modules must be reviewed before adding their app/model pairs.
BUSINESS_MODELS = {('business','department'), ('business','employee'), ('business','project')}
REPORT_PERMISSION = 'accounts.view_workspace_report'

def allowed_permissions():
    from django.db.models import Q
    query = Q(content_type__app_label='accounts', content_type__model='user', codename='view_workspace_report')
    for app, model in BUSINESS_MODELS:
        query |= Q(content_type__app_label=app, content_type__model=model, codename__in=[f'{action}_{model}' for action in ('view','add','change','delete')])
    return Permission.objects.filter(query).select_related('content_type').order_by('content_type__app_label','content_type__model','codename')

def custom_roles():
    return Group.objects.filter(name__startswith=PREFIX)

def authorize(actor):
    if not (actor.is_authenticated and actor.is_active and actor.is_super_admin):
        raise PermissionDenied

@transaction.atomic
def assign_roles(actor, account_id, ids):
    authorize(actor)
    account = User.objects.select_for_update().get(pk=account_id, role__in=['USER','ADMIN'], is_staff=False, is_superuser=False)
    groups = list(custom_roles().select_for_update().filter(pk__in=ids).order_by('pk'))
    if {g.pk for g in groups} != set(ids):
        raise PermissionDenied
    account.groups.remove(*account.groups.filter(name__startswith=PREFIX))
    account.groups.add(*groups)

@transaction.atomic
def delete_role(actor, pk):
    authorize(actor)
    group = custom_roles().select_for_update().get(pk=pk)
    if User.objects.filter(groups=group).exists():
        return False
    group.delete()
    return True
